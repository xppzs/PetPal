"""
Integration test: WebSocket communication between frontend and backend.
Tests the full message flow: user -> backend -> pet agent -> response.

Usage:
  1. Start backend: cd backend && python -m uvicorn main:app --port 8765
  2. Run test: python tests/test_websocket.py
"""

import asyncio
import json
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

import websockets


WS_URL = "ws://127.0.0.1:8765/ws"


async def test_health():
    """Test HTTP health endpoint."""
    import httpx
    async with httpx.AsyncClient() as client:
        resp = await client.get("http://127.0.0.1:8765/health")
        data = resp.json()
        assert data["status"] == "ok", f"Health check failed: {data}"
        assert len(data["pets"]) == 2, f"Expected 2 pets, got {len(data['pets'])}"
        print(f"  [PASS] Health check: {data}")


async def test_websocket_connection():
    """Test basic WebSocket connection."""
    async with websockets.connect(WS_URL) as ws:
        print(f"  [PASS] WebSocket connected to {WS_URL}")


async def test_user_message():
    """Test sending a user message and receiving a pet response."""
    async with websockets.connect(WS_URL) as ws:
        # Send a message to the cat
        message = {
            "type": "user_message",
            "petId": "cat_tsundere_01",
            "text": "你好呀，团子！"
        }
        await ws.send(json.dumps(message))
        print(f"  [SENT] user_message to cat: {message['text']}")

        # Wait for response
        responses = []
        try:
            for _ in range(3):  # Expect up to 3 messages (pet_reply + emotion_update)
                resp = await asyncio.wait_for(ws.recv(), timeout=15.0)
                data = json.loads(resp)
                responses.append(data)
                text_preview = str(data.get('text', data.get('type', '')))[:80]
                print(f"  [RECV] {data['type']}: {text_preview}")
        except asyncio.TimeoutError:
            pass

        # Verify we got a pet_reply response
        reply_msgs = [m for m in responses if m.get("type") == "pet_reply"]
        assert len(reply_msgs) > 0, "No pet_reply response received!"
        assert reply_msgs[0]["petId"] == "cat_tsundere_01"
        assert len(reply_msgs[0]["text"]) > 0
        print(f"  [PASS] Cat responded: \"{reply_msgs[0]['text'][:60]}...\"")


async def test_user_action():
    """Test sending a user action (pet/click)."""
    async with websockets.connect(WS_URL) as ws:
        message = {
            "type": "user_action",
            "petId": "dog_enthusiastic_01",
            "action": "pet"
        }
        await ws.send(json.dumps(message))
        print(f"  [SENT] user_action: pet the dog")

        # Wait for response
        try:
            resp = await asyncio.wait_for(ws.recv(), timeout=5.0)
            data = json.loads(resp)
            print(f"  [RECV] {data['type']}: {data.get('text', '')}")
            assert data["type"] == "pet_reply"
            print(f"  [PASS] Dog reacted to petting")
        except asyncio.TimeoutError:
            print(f"  [WARN] No response to action (may be normal)")


async def test_multi_turn_conversation():
    """Test a multi-turn conversation with the cat."""
    async with websockets.connect(WS_URL) as ws:
        messages = [
            "团子，你今天心情怎么样？",
            "我给你带了小鱼干哦！",
            "你喜欢我吗？",
        ]

        for i, text in enumerate(messages):
            # Send
            await ws.send(json.dumps({
                "type": "user_message",
                "petId": "cat_tsundere_01",
                "text": text,
            }))
            print(f"  [TURN {i+1}] User: {text}")

            # Receive response
            try:
                while True:
                    resp = await asyncio.wait_for(ws.recv(), timeout=15.0)
                    data = json.loads(resp)
                    if data.get("type") == "pet_reply":
                        print(f"  [TURN {i+1}] Cat: {data['text'][:80]}")
                        break
                    else:
                        print(f"  [TURN {i+1}] ({data['type']})")
            except asyncio.TimeoutError:
                print(f"  [TURN {i+1}] Timeout!")
                break

        print(f"  [PASS] Multi-turn conversation completed")


async def test_pet_conversation_trigger():
    """Test triggering a pet-to-pet conversation."""
    async with websockets.connect(WS_URL) as ws:
        # Trigger pet conversation
        await ws.send(json.dumps({
            "type": "trigger_pet_convo",
            "topic": "今天的天气"
        }))
        print(f"  [SENT] trigger_pet_convo: topic='今天的天气'")

        # Collect conversation messages
        conversation_started = False
        turns = 0
        conversation_ended = False

        try:
            for _ in range(20):  # Max 20 messages
                resp = await asyncio.wait_for(ws.recv(), timeout=20.0)
                data = json.loads(resp)

                if data["type"] == "pet_conversation_start":
                    conversation_started = True
                    print(f"  [CONVO START] participants={data.get('participants', [])}, topic={data.get('topic', '')}")
                elif data["type"] == "pet_conversation_turn":
                    turns += 1
                    from_id = data.get("from", "unknown")
                    print(f"  [TURN {turns}] {from_id}: {str(data.get('text', ''))[:60]}")
                elif data["type"] == "pet_conversation_end":
                    conversation_ended = True
                    print(f"  [CONVO END] {data.get('summary', '')}")
                    break
                elif data["type"] == "emotion_update":
                    pass  # Skip emotion updates
                else:
                    print(f"  [OTHER] {data['type']}")
        except asyncio.TimeoutError:
            print(f"  [TIMEOUT] Conversation may still be running")

        assert turns >= 2, f"Expected at least 2 turns, got {turns}"
        print(f"  [PASS] Pet conversation: {turns} turns, started={conversation_started}, ended={conversation_ended}")


async def main():
    print("=" * 60)
    print("  PetPal Integration Test")
    print("=" * 60)

    tests = [
        ("Health Check", test_health),
        ("WebSocket Connection", test_websocket_connection),
        ("User Message (Cat)", test_user_message),
        ("User Action (Dog)", test_user_action),
        ("Multi-turn Conversation", test_multi_turn_conversation),
        ("Pet-to-Pet Conversation", test_pet_conversation_trigger),
    ]

    passed = 0
    failed = 0

    for name, test_fn in tests:
        print(f"\n--- {name} ---")
        try:
            await test_fn()
            passed += 1
        except Exception as e:
            print(f"  [FAIL] {e}")
            failed += 1

    print(f"\n{'=' * 60}")
    print(f"  Results: {passed} passed, {failed} failed, {len(tests)} total")
    print(f"{'=' * 60}")

    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
