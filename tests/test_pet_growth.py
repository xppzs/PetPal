import asyncio
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from agents.growth import level_for_xp, reward_for_event
from fastapi.testclient import TestClient
import main
from memory.sqlite_store import SQLiteStore
from models.conversation import ClientMessage


class GrowthRuleTests(unittest.TestCase):
    def test_level_thresholds_increase_monotonically(self):
        self.assertEqual(level_for_xp(0), 1)
        self.assertEqual(level_for_xp(99), 1)
        self.assertEqual(level_for_xp(100), 2)
        self.assertEqual(level_for_xp(299), 2)
        self.assertEqual(level_for_xp(300), 3)

    def test_known_growth_events_have_distinct_rewards(self):
        self.assertEqual(reward_for_event("pet"), 1)
        self.assertEqual(reward_for_event("chat"), 3)
        self.assertEqual(reward_for_event("feed"), 5)
        self.assertEqual(reward_for_event("play"), 6)

    def test_unknown_growth_events_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported growth event"):
            reward_for_event("teleport")


class SQLiteGrowthStoreTests(unittest.TestCase):
    def test_growth_profile_persists_rewards_and_event_counts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = str(Path(temp_dir) / "growth.db")
            store = SQLiteStore(db_path)
            try:
                initial = store.get_pet_growth("dog_enthusiastic_01")
                first = store.reward_pet_growth("dog_enthusiastic_01", "play")
                second = store.reward_pet_growth("dog_enthusiastic_01", "play")
            finally:
                store.close()

            reopened = SQLiteStore(db_path)
            try:
                persisted = reopened.get_pet_growth("dog_enthusiastic_01")
            finally:
                reopened.close()

        self.assertEqual(initial["xp"], 0)
        self.assertEqual(initial["level"], 1)
        self.assertEqual(initial["interactionCount"], 0)
        self.assertIsNone(initial["lastInteractionAt"])
        self.assertEqual(first["xp"], 6)
        self.assertEqual(second["xp"], 12)
        self.assertEqual(persisted["xp"], 12)
        self.assertEqual(persisted["level"], 1)
        self.assertEqual(persisted["interactionCount"], 2)
        self.assertEqual(persisted["eventCounts"], {"play": 2})
        self.assertIsInstance(persisted["createdAt"], float)
        self.assertIsInstance(persisted["lastInteractionAt"], float)


class FakeGrowthStore:
    def __init__(self):
        self.rewards = []

    def get_pet_growth(self, pet_id):
        return {"petId": pet_id, "xp": 9, "level": 1}

    def reward_pet_growth(self, pet_id, event):
        self.rewards.append((pet_id, event))
        return self.get_pet_growth(pet_id)


class FakeGrowthAgent:
    def __init__(self):
        self.emotion_engine = SimpleNamespace(
            get_state_dict=lambda: {"primaryEmotion": "happy"}
        )

    async def respond_to_user(self, _text):
        return SimpleNamespace(text="hello", emotion="happy")

    def handle_action(self, _action):
        return SimpleNamespace(text="thanks", emotion="happy")


class BackendGrowthTests(unittest.TestCase):
    def setUp(self):
        self.previous_orchestrator = main.orchestrator
        self.store = FakeGrowthStore()
        self.agent = FakeGrowthAgent()
        main.orchestrator = SimpleNamespace(
            agents={"dog_enthusiastic_01": self.agent}
        )
        self.store_patch = patch.object(main, "get_store", return_value=self.store)
        self.store_patch.start()

    def tearDown(self):
        self.store_patch.stop()
        main.orchestrator = self.previous_orchestrator
        main.connected_clients.clear()

    def test_growth_endpoint_returns_known_profile_and_rejects_unknown_pet(self):
        client = TestClient(main.app)

        known = client.get("/api/agents/growth/dog_enthusiastic_01")
        unknown = client.get("/api/agents/growth/not-real")

        self.assertEqual(known.status_code, 200)
        self.assertEqual(known.json()["xp"], 9)
        self.assertEqual(unknown.status_code, 404)

    def test_user_action_rewards_the_matching_growth_event(self):
        asyncio.run(main.handle_message(ClientMessage(
            type="user_action",
            petId="dog_enthusiastic_01",
            action="play",
        )))

        self.assertEqual(self.store.rewards, [("dog_enthusiastic_01", "play")])

    def test_user_message_rewards_chat_growth(self):
        asyncio.run(main.handle_message(ClientMessage(
            type="user_message",
            petId="dog_enthusiastic_01",
            text="hello",
        )))

        self.assertEqual(self.store.rewards, [("dog_enthusiastic_01", "chat")])

    def test_drag_action_remains_valid_without_rewarding_growth(self):
        asyncio.run(main.handle_message(ClientMessage(
            type="user_action",
            petId="dog_enthusiastic_01",
            action="drag",
        )))

        self.assertEqual(self.store.rewards, [])


if __name__ == "__main__":
    unittest.main()
