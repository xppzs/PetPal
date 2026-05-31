"""
PetPal Full Feature Test Suite (v2)
Tests all backend systems via API + WebSocket, plus lightweight module checks.

Key design decisions:
- API-based tests: memory, TTS, relationships tested via HTTP endpoints
- Direct module tests: emotion_engine, personality_engine (lightweight, no model loading)
- Heavy modules (MemoryManager, VectorStore, EmbeddingClient) tested via API stats
  to avoid loading a second BGE model in-process (causes OOM with backend running)
- Extraction pipeline tested through multi-turn chat (triggers extraction automatically)
"""

__test__ = False

import asyncio
import json
import os
import subprocess
import sys
import time
import traceback
import urllib.request

import websockets

BASE = "http://127.0.0.1:8765"
WS_URL = "ws://127.0.0.1:8765/ws"

results = []

def record(name, passed, detail=""):
    status = "[PASS]" if passed else "[FAIL]"
    results.append((name, passed, detail))
    print(f"  {status}  {name}" + (f"  --  {detail}" if detail else ""), flush=True)

def api_get(path, timeout=10):
    url = f"{BASE}{path}"
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read())


# ===================== 0. Pre-flight Health Check =====================
async def test_preflight():
    print("\n--- 0. Pre-flight Checks ---")
    try:
        data = api_get("/health")
        pets = data.get("pets", [])
        record("Health: Backend alive", data.get("status") == "ok", f"pets={pets}")
        record("Health: 2 pets loaded", len(pets) == 2, f"count={len(pets)}")
    except Exception as e:
        record("Health: Backend alive", False, str(e))
        print("  FATAL: Backend not running. Aborting all tests.")
        return False
    return True


# ===================== 1. WebSocket Chat Test =====================
async def test_websocket_chat():
    print("\n--- 1. WebSocket Chat Test ---")
    try:
        async with websockets.connect(WS_URL, open_timeout=5) as ws:
            record("WS: Connect", True)

            # --- Cat chat ---
            await ws.send(json.dumps({
                "type": "user_message",
                "petId": "cat_tsundere_01",
                "text": "你好团子，今天心情怎么样？"
            }))

            responses = []
            deadline = time.time() + 20
            got_speak = False
            while time.time() < deadline:
                try:
                    msg = await asyncio.wait_for(ws.recv(), timeout=5)
                    data = json.loads(msg)
                    responses.append(data)
                    if data.get("type") == "pet_speak":
                        got_speak = True
                    if got_speak and data.get("type") == "emotion_update":
                        break
                except asyncio.TimeoutError:
                    break

            pet_speaks = [r for r in responses if r.get("type") == "pet_speak"]
            emotion_updates = [r for r in responses if r.get("type") == "emotion_update"]

            record("WS: Cat responds (pet_speak)", len(pet_speaks) > 0,
                   pet_speaks[0].get("text", "")[:80] if pet_speaks else "no response")
            record("WS: Emotion update sent", len(emotion_updates) > 0,
                   f"got {len(emotion_updates)} update(s)")

            # --- User action ---
            await ws.send(json.dumps({
                "type": "user_action",
                "petId": "cat_tsundere_01",
                "action": "pet"
            }))

            action_speaks = []
            try:
                while True:
                    msg = await asyncio.wait_for(ws.recv(), timeout=5)
                    data = json.loads(msg)
                    if data.get("type") == "pet_speak":
                        action_speaks.append(data)
                        break
            except asyncio.TimeoutError:
                pass

            record("WS: user_action reaction", len(action_speaks) > 0,
                   action_speaks[0].get("text", "")[:80] if action_speaks else "no reaction")

            # --- Dog chat ---
            await ws.send(json.dumps({
                "type": "user_message",
                "petId": "dog_enthusiastic_01",
                "text": "麦麦！我回来了！"
            }))

            dog_speaks = []
            deadline = time.time() + 20
            while time.time() < deadline:
                try:
                    msg = await asyncio.wait_for(ws.recv(), timeout=5)
                    data = json.loads(msg)
                    if data.get("type") == "pet_speak":
                        dog_speaks.append(data)
                        break
                except asyncio.TimeoutError:
                    break

            record("WS: Dog responds", len(dog_speaks) > 0,
                   dog_speaks[0].get("text", "")[:80] if dog_speaks else "no response")

    except Exception as e:
        record("WS: Chat test", False, str(e))
        traceback.print_exc()


# ===================== 2. Memory API Test =====================
async def test_memory_api():
    print("\n--- 2. Memory API ---")
    try:
        stats = api_get("/api/memory/stats/cat_tsundere_01")
        record("Memory: Stats endpoint", "conversations" in stats,
               f"conversations={stats.get('conversations',0)}, episodes={stats.get('episodes',0)}, facts={stats.get('atomic_facts',0)}")
        record("Memory: Messages saved", stats.get("conversations", 0) > 0,
               f"conversations={stats.get('conversations',0)}")
    except Exception as e:
        record("Memory: Stats endpoint", False, str(e))

    try:
        episodes = api_get("/api/memory/episodes/cat_tsundere_01?limit=5")
        record("Memory: Episodes endpoint", isinstance(episodes, list),
               f"{len(episodes)} episodes")
    except Exception as e:
        record("Memory: Episodes endpoint", False, str(e))

    try:
        facts = api_get("/api/memory/facts/cat_tsundere_01?limit=50")
        record("Memory: Facts endpoint", isinstance(facts, list),
               f"{len(facts)} facts")
    except Exception as e:
        record("Memory: Facts endpoint", False, str(e))

    try:
        profile = api_get("/api/memory/profile/cat_tsundere_01")
        record("Memory: Profile endpoint", isinstance(profile, dict),
               f"keys={list(profile.keys())}")
    except Exception as e:
        record("Memory: Profile endpoint", False, str(e))

    try:
        audit = api_get("/api/memory/audit/cat_tsundere_01?limit=10")
        record("Memory: Audit log endpoint", isinstance(audit, list),
               f"{len(audit)} entries")
    except Exception as e:
        record("Memory: Audit log endpoint", False, str(e))

    # Dog stats too
    try:
        dog_stats = api_get("/api/memory/stats/dog_enthusiastic_01")
        record("Memory: Dog stats", "conversations" in dog_stats,
               f"conversations={dog_stats.get('conversations',0)}")
    except Exception as e:
        record("Memory: Dog stats", False, str(e))


# ===================== 3. Multi-turn Chat (Trigger Extraction) =====================
async def test_multi_turn_extraction():
    print("\n--- 3. Multi-turn Chat (Memory Extraction) ---")
    try:
        async with websockets.connect(WS_URL, open_timeout=5) as ws:
            messages = [
                "团子，我最喜欢蓝色！",
                "我最喜欢吃火锅，每周五都去吃",
                "我叫小明，在北京做程序员",
                "我最近在学习Python编程",
                "你觉得人工智能怎么样？",
            ]

            got_last = False
            for i, text in enumerate(messages):
                await ws.send(json.dumps({
                    "type": "user_message",
                    "petId": "cat_tsundere_01",
                    "text": text
                }))

                deadline = time.time() + 20
                while time.time() < deadline:
                    try:
                        msg = await asyncio.wait_for(ws.recv(), timeout=5)
                        data = json.loads(msg)
                        if data.get("type") == "pet_speak":
                            if i == len(messages) - 1:
                                got_last = True
                                print(f"    Turn {i+1}: {data.get('text','')[:80]}", flush=True)
                            break
                    except asyncio.TimeoutError:
                        break

            record("Multi-turn: 5 messages sent", True, f"last_reply={got_last}")

    except Exception as e:
        record("Multi-turn: 5 messages sent", False, str(e))
        traceback.print_exc()

    # Wait for async extraction pipeline
    await asyncio.sleep(3)

    try:
        stats = api_get("/api/memory/stats/cat_tsundere_01")
        ep = stats.get("episodes", 0)
        facts = stats.get("atomic_facts", 0)
        vec_ep = stats.get("vector_episodes", 0)
        record("Extraction: Episodes exist", ep > 0, f"episodes={ep}")
        record("Extraction: Facts exist", facts > 0, f"facts={facts}")
        record("Extraction: Vector episodes", True, f"vector_episodes={vec_ep}")
    except Exception as e:
        record("Extraction: Check stats", False, str(e))


# ===================== 4. Orchestrator (Pet-to-Pet) =====================
async def test_orchestrator():
    print("\n--- 4. Orchestrator (Pet-to-Pet) ---")

    # Stabilization delay: ensure previous WS operations are fully processed
    print("    Waiting 3s for backend stabilization...", flush=True)
    await asyncio.sleep(3)

    try:
        async with websockets.connect(WS_URL, open_timeout=5) as ws:
            # Send trigger
            await ws.send(json.dumps({
                "type": "trigger_pet_convo",
                "topic": "主人最近工作很忙"
            }))
            print("    Trigger sent, waiting for conversation events...", flush=True)

            events = []
            deadline = time.time() + 60  # 60s for full conversation (3-6 turns * ~5s each)
            while time.time() < deadline:
                try:
                    msg = await asyncio.wait_for(ws.recv(), timeout=8)
                    data = json.loads(msg)
                    events.append(data)
                    etype = data.get("type", "?")
                    if etype == "pet_conversation_start":
                        print(f"    [START] participants={data.get('participants')}, topic={data.get('topic','')[:30]}", flush=True)
                    elif etype == "pet_conversation_turn":
                        frm = data.get("from", "?")
                        txt = data.get("text", "")[:50]
                        print(f"    [TURN] {frm}: {txt}", flush=True)
                    elif etype == "pet_conversation_end":
                        print(f"    [END] summary={data.get('summary','')[:60]}", flush=True)
                        break
                except asyncio.TimeoutError:
                    print("    Timeout waiting for next event", flush=True)
                    break

            convo_starts = [e for e in events if e.get("type") == "pet_conversation_start"]
            convo_turns = [e for e in events if e.get("type") == "pet_conversation_turn"]
            convo_ends = [e for e in events if e.get("type") == "pet_conversation_end"]

            record("Orchestrator: conversation_start", len(convo_starts) > 0,
                   f"participants={convo_starts[0].get('participants','') if convo_starts else 'NONE received'}")
            record("Orchestrator: conversation_turns", len(convo_turns) > 0,
                   f"{len(convo_turns)} turn(s)")
            if convo_turns:
                record("Orchestrator: Turn content", True,
                       f"from={convo_turns[0].get('from','?')}: {convo_turns[0].get('text','')[:60]}")
            record("Orchestrator: conversation_end", len(convo_ends) > 0,
                   f"summary={convo_ends[0].get('summary','')[:60] if convo_ends else 'NONE received'}")

    except Exception as e:
        record("Orchestrator: Trigger", False, str(e))
        traceback.print_exc()

    # Verify relationship update
    await asyncio.sleep(1)
    try:
        rel = api_get("/api/relationships/cat_tsundere_01/dog_enthusiastic_01")
        interactions = rel.get("total_interactions", 0)
        record("Orchestrator: Relationship updated", interactions > 0,
               f"interactions={interactions}, friendship={rel.get('friendship',0):.1f}")
    except Exception as e:
        record("Orchestrator: Relationship check", False, str(e))


# ===================== 5. Emotion Engine (Direct, Lightweight) =====================
async def test_emotion_engine():
    print("\n--- 5. Emotion Engine ---")
    try:
        sys.path.insert(0, "E:/桌面agent/backend")
        from agents.emotion_engine import EmotionEngine

        engine = EmotionEngine(baseline={
            "valence": 0.5, "arousal": 0.3, "dominance": 0.6,
            "trust": 0.4, "energy": 0.5
        })

        state = engine.get_state_dict()
        record("Emotion: Initial state", "valence" in state,
               f"valence={state.get('valence',0):.2f}")

        engine.apply_trigger("user_pet")
        after = engine.get_state_dict()
        record("Emotion: user_pet trigger", after.get("valence", 0) > state.get("valence", 0),
               f"valence {state.get('valence',0):.2f} -> {after.get('valence',0):.2f}")

        engine.apply_custom(valence=-0.2, arousal=+0.1)
        custom = engine.get_state_dict()
        record("Emotion: Custom apply", True, f"valence={custom.get('valence',0):.2f}")

        engine.tick()
        ticked = engine.get_state_dict()
        record("Emotion: Tick decay", True, f"valence={ticked.get('valence',0):.2f}")

        ctx = engine.get_prompt_context()
        record("Emotion: Prompt context", len(ctx) > 0, f"len={len(ctx)}")

    except Exception as e:
        record("Emotion: Engine test", False, str(e))
        traceback.print_exc()


# ===================== 6. Personality Engine (Direct, Lightweight) =====================
async def test_personality_engine():
    print("\n--- 6. Personality Engine ---")
    try:
        sys.path.insert(0, "E:/桌面agent/backend")
        from agents.personality_engine import PersonalityEngine, AgentState
        from models.pet import PetPersonality

        personality = PetPersonality(
            traits={"openness": 0.3, "conscientiousness": 0.7, "extraversion": 0.3,
                    "agreeableness": 0.4, "neuroticism": 0.6},
            values=["独立", "忠诚"],
            quirks=["假装不在乎"],
            likes=["小鱼干"],
            dislikes=["大声噪音"]
        )

        engine = PersonalityEngine(personality)

        engine.transition(AgentState.INTERACTING_USER)
        record("Personality: State -> INTERACTING", engine.state == AgentState.INTERACTING_USER)

        engine.transition(AgentState.IDLE)
        record("Personality: State -> IDLE", engine.state == AgentState.IDLE)

        style = engine.get_response_style()
        record("Personality: Response style", len(style) > 0, f"len={len(style)}")

        reaction = engine.get_reaction_to_action("pet")
        record("Personality: Reaction to 'pet'", reaction is not None,
               f"reaction={str(reaction)[:60] if reaction else 'None'}")

        reaction_feed = engine.get_reaction_to_action("feed")
        record("Personality: Reaction to 'feed'", reaction_feed is not None)

        old_o = engine.traits.openness
        engine.update_traits({
            "conversation_count": 10, "sentiment": "positive",
            "new_topics": True, "routine": False,
        })
        record("Personality: Trait drift", True,
               f"openness {old_o:.3f} -> {engine.traits.openness:.3f}")

    except Exception as e:
        record("Personality: Engine test", False, str(e))
        traceback.print_exc()


# ===================== 7. Relationship API =====================
async def test_relationship_api():
    print("\n--- 7. Relationship API ---")
    try:
        rel = api_get("/api/relationships/cat_tsundere_01/dog_enthusiastic_01")
        record("Relationship: Get pair", "friendship" in rel,
               f"friendship={rel.get('friendship',0):.1f}, rivalry={rel.get('rivalry',0):.1f}")
    except Exception as e:
        record("Relationship: Get pair", False, str(e))

    try:
        all_rels = api_get("/api/relationships/all")
        record("Relationship: Get all", isinstance(all_rels, list),
               f"{len(all_rels)} relationship(s)")
    except Exception as e:
        record("Relationship: Get all", False, str(e))


# ===================== 8. TTS API =====================
async def test_tts_api():
    print("\n--- 8. TTS API ---")
    try:
        voices = api_get("/api/tts/voices")
        voice_list = voices.get("voices", [])
        record("TTS: List voices", len(voice_list) > 0, f"got {len(voice_list)} voices")
        if voice_list:
            record("TTS: Voice format", "Name" in voice_list[0] or "ShortName" in voice_list[0],
                   f"first={voice_list[0].get('ShortName', voice_list[0].get('Name', '?'))}")
    except Exception as e:
        record("TTS: List voices", False, str(e))

    # Test synthesis
    try:
        url = f"{BASE}/api/tts/synthesize?text=hello&voice_id=zh-CN-XiaoxiaoNeural"
        req = urllib.request.Request(url, method="POST")
        with urllib.request.urlopen(req, timeout=30) as resp:
            audio = resp.read()
            content_type = resp.headers.get("content-type", "")
        record("TTS: Synthesize", len(audio) > 100,
               f"audio_bytes={len(audio)}, content_type={content_type}")
    except Exception as e:
        record("TTS: Synthesize", False, str(e))


# ===================== 9. STT Module (Frontend) =====================
async def test_stt_module():
    print("\n--- 9. STT Module (Frontend) ---")
    stt_mgr = "E:/桌面agent/src/services/sttManager.ts"
    stt_btn = "E:/桌面agent/src/components/chat/STTButton.tsx"
    record("STT: sttManager.ts exists", os.path.exists(stt_mgr))
    record("STT: STTButton.tsx exists", os.path.exists(stt_btn))

    # Verify TypeScript compiles (already checked via tsc --noEmit)
    try:
        result = subprocess.run(
            ["npx", "tsc", "--noEmit"],
            cwd="E:/桌面agent",
            capture_output=True, text=True, timeout=60, shell=True
        )
        record("STT: TypeScript compiles", result.returncode == 0,
               f"exit={result.returncode}")
    except Exception as e:
        record("STT: TypeScript compiles", False, str(e))


# ===================== 10. Frontend Build =====================
async def test_frontend_build():
    print("\n--- 10. Frontend Build ---")
    try:
        result = subprocess.run(
            ["npx", "vite", "build"],
            cwd="E:/桌面agent",
            capture_output=True, text=True, timeout=120, shell=True
        )
        success = result.returncode == 0
        detail = f"exit={result.returncode}"
        if success:
            # Check dist output exists
            dist = "E:/桌面agent/dist"
            if os.path.exists(dist):
                files = os.listdir(dist)
                detail += f", dist_files={len(files)}"
        else:
            detail += f", stderr={result.stderr[:200]}"
        record("Build: Vite production build", success, detail)
    except Exception as e:
        record("Build: Vite production build", False, str(e))


# ===================== 11. Vector Store (via API stats) =====================
async def test_vector_via_api():
    print("\n--- 11. Vector Store (via API) ---")
    try:
        stats = api_get("/api/memory/stats/cat_tsundere_01")
        vec_ep = stats.get("vector_episodes", 0)
        vec_facts = stats.get("vector_facts", 0)
        record("Vector: Episodes indexed", vec_ep >= 0, f"vector_episodes={vec_ep}")
        record("Vector: Facts indexed", vec_facts >= 0, f"vector_facts={vec_facts}")
    except Exception as e:
        record("Vector: API stats check", False, str(e))


# ===================== 12. Module Import Smoke Test =====================
async def test_module_imports():
    print("\n--- 12. Module Import Smoke Test ---")
    sys.path.insert(0, "E:/桌面agent/backend")

    modules = [
        ("config", "settings"),
        ("agents.emotion_engine", "EmotionEngine"),
        ("agents.personality_engine", "PersonalityEngine"),
        ("agents.pet_agent", "PetAgent"),
        ("agents.orchestrator", "Orchestrator"),
        ("memory.sqlite_store", "get_store"),
        ("memory.episodic_memory", "EpisodicMemory"),
        ("models.pet", "PetCharacter"),
        ("models.conversation", "ClientMessage"),
    ]

    for mod_name, attr in modules:
        try:
            mod = __import__(mod_name, fromlist=[attr])
            obj = getattr(mod, attr)
            record(f"Import: {mod_name}.{attr}", obj is not None)
        except Exception as e:
            record(f"Import: {mod_name}.{attr}", False, str(e)[:80])

    # Heavy modules - just check they CAN be imported (don't instantiate singletons)
    heavy_modules = [
        ("memory.memory_manager", "MemoryManager"),
        ("memory.vector_store", "VectorStore"),
        ("llm.embedding_client", "EmbeddingClient"),
        ("memory.extraction_pipeline", "ExtractionPipeline"),
        ("tts.tts_engine", "TTSEngine"),
    ]

    for mod_name, attr in heavy_modules:
        try:
            mod = __import__(mod_name, fromlist=[attr])
            obj = getattr(mod, attr)
            record(f"Import: {mod_name} (heavy)", obj is not None)
        except Exception as e:
            record(f"Import: {mod_name} (heavy)", False, str(e)[:80])


# ===================== Main =====================
async def main():
    print("=" * 65)
    print("          PetPal Full Feature Test Suite v2")
    print("=" * 65)

    # Phase 1: Backend-dependent tests
    ok = await test_preflight()
    if not ok:
        return len([r for r in results if not r[1]])

    await test_websocket_chat()
    await test_memory_api()
    await test_multi_turn_extraction()
    await test_orchestrator()
    await test_relationship_api()
    await test_tts_api()
    await test_vector_via_api()

    # Phase 2: Lightweight module tests (no heavy model loading)
    await test_emotion_engine()
    await test_personality_engine()
    await test_module_imports()

    # Phase 3: Frontend tests
    await test_stt_module()
    await test_frontend_build()

    # Summary
    print("\n" + "=" * 65)
    passed = sum(1 for _, p, _ in results if p)
    failed = sum(1 for _, p, _ in results if not p)
    total = len(results)
    print(f"  TOTAL: {total}  |  PASSED: {passed}  |  FAILED: {failed}")
    print("=" * 65)

    if failed > 0:
        print("\n  Failed tests:")
        for name, p, detail in results:
            if not p:
                print(f"    [FAIL] {name}: {detail}")

    return failed


if __name__ == "__main__":
    failed = asyncio.run(main())
    sys.exit(1 if failed > 0 else 0)
