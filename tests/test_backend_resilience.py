import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

import main
from agents.orchestrator import Orchestrator
from fastapi.testclient import TestClient


class DisconnectingClient:
    async def send_text(self, _data: str):
        main.connected_clients.remove(self)
        raise RuntimeError("client disconnected while broadcasting")


class WaitingClient:
    def __init__(self, release: asyncio.Event):
        self.release = release
        self.started = asyncio.Event()

    async def send_text(self, _data: str):
        self.started.set()
        await self.release.wait()


class BackendBroadcastTests(unittest.TestCase):
    def tearDown(self):
        main.connected_clients.clear()

    def test_broadcast_tolerates_a_client_removed_during_send(self):
        client = DisconnectingClient()
        main.connected_clients.append(client)

        asyncio.run(main.broadcast({"type": "test"}))

        self.assertEqual(main.connected_clients, [])

    def test_broadcast_sends_to_clients_concurrently(self):
        async def run_scenario():
            release = asyncio.Event()
            first = WaitingClient(release)
            second = WaitingClient(release)
            main.connected_clients.extend([first, second])

            task = asyncio.create_task(main.broadcast({"type": "test"}))
            try:
                await asyncio.wait_for(
                    asyncio.gather(first.started.wait(), second.started.wait()),
                    timeout=0.1,
                )
                both_started = True
            except asyncio.TimeoutError:
                both_started = False
            release.set()
            await task
            return both_started

        self.assertTrue(asyncio.run(run_scenario()))


class ClientMessageValidationTests(unittest.TestCase):
    def test_rejects_unknown_websocket_message_types(self):
        with self.assertRaisesRegex(ValueError, "Unsupported message type"):
            main.validate_client_message({"type": "not_real"})

    def test_rejects_blank_user_messages(self):
        with self.assertRaisesRegex(ValueError, "text is required"):
            main.validate_client_message({
                "type": "user_message",
                "petId": "cat_tsundere_01",
                "text": "   ",
            })

    def test_normalizes_valid_user_messages(self):
        message = main.validate_client_message({
            "type": "user_message",
            "petId": "cat_tsundere_01",
            "text": "  hello  ",
        })

        self.assertEqual(message.text, "hello")


class ApiErrorHandlingTests(unittest.TestCase):
    def test_global_error_response_does_not_leak_internal_details(self):
        response = asyncio.run(
            main.global_exception_handler(None, RuntimeError("private detail"))
        )

        self.assertNotIn(b"private detail", response.body)

    def test_memory_api_rejects_unbounded_query_limits(self):
        client = TestClient(main.app)

        response = client.get("/api/memory/episodes/test-pet?limit=1000000")

        self.assertEqual(response.status_code, 422)


class OrchestratorLifecycleTests(unittest.TestCase):
    def test_start_is_idempotent(self):
        orchestrator = Orchestrator.__new__(Orchestrator)
        orchestrator._running = True
        orchestrator._task = None
        orchestrator._proactive_task = None

        with patch("agents.orchestrator.asyncio.create_task") as create_task:
            orchestrator.start()

        create_task.assert_not_called()

    def test_requested_conversations_are_owned_and_cancelled_on_stop(self):
        async def run_scenario():
            blocker = asyncio.Event()
            orchestrator = Orchestrator.__new__(Orchestrator)
            orchestrator._running = True
            orchestrator._task = None
            orchestrator._proactive_task = None
            orchestrator._manual_tasks = set()

            async def trigger_conversation(_topic=None):
                await blocker.wait()

            orchestrator.trigger_conversation = trigger_conversation
            orchestrator.request_conversation("hello")
            await asyncio.sleep(0)
            tasks = list(orchestrator._manual_tasks)
            orchestrator.stop()
            await asyncio.gather(*tasks, return_exceptions=True)
            return tasks

        tasks = asyncio.run(run_scenario())
        self.assertEqual(len(tasks), 1)
        self.assertTrue(tasks[0].cancelled())


if __name__ == "__main__":
    unittest.main()
