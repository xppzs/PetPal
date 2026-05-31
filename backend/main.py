"""
PetPal Backend - FastAPI + WebSocket server
AI brain for the desktop pet agent system.
"""

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse

from config import settings
from agents.orchestrator import Orchestrator
from agents.growth import GROWTH_EVENT_XP
from agents.pet_agent import PetAgent
from agents.emotion_engine import EmotionEngine
from agents.personality_engine import PersonalityEngine
from models.pet import PetCharacter
from models.conversation import ClientMessage
from memory.memory_manager import get_memory_manager
from memory.sqlite_store import get_store
from tts.tts_engine import TTSEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("petpal")

# Global state
orchestrator: Optional[Orchestrator] = None
connected_clients: list[WebSocket] = []
tts_engine: Optional[TTSEngine] = None


async def broadcast(message: dict):
    """Send a message to all connected WebSocket clients."""
    data = json.dumps(message, ensure_ascii=False)
    clients = list(connected_clients)

    async def send(client: WebSocket):
        try:
            await client.send_text(data)
            return None
        except Exception:
            return client

    disconnected = await asyncio.gather(*(send(client) for client in clients))
    for client in disconnected:
        if client is not None and client in connected_clients:
            connected_clients.remove(client)


def validate_client_message(payload: object) -> ClientMessage:
    """Validate and normalize one renderer WebSocket message."""
    try:
        message = ClientMessage.model_validate(payload)
    except Exception as exc:
        raise ValueError("Invalid message payload") from exc

    if message.type == "user_message":
        if not message.petId:
            raise ValueError("petId is required for user_message")
        text = (message.text or "").strip()
        if not text:
            raise ValueError("text is required for user_message")
        return message.model_copy(update={"text": text})

    if message.type == "user_action":
        if not message.petId:
            raise ValueError("petId is required for user_action")
        if message.action not in {"pet", "feed", "play", "drag"}:
            raise ValueError("Unsupported user action")
        return message

    if message.type == "trigger_pet_convo":
        topic = message.topic.strip() if message.topic else None
        return message.model_copy(update={"topic": topic or None})

    raise ValueError(f"Unsupported message type: {message.type}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    global orchestrator, tts_engine

    logger.info("Starting PetPal backend...")

    # Load pet characters
    pets = PetCharacter.load_defaults()
    logger.info(f"Loaded {len(pets)} pet characters: {[p.name for p in pets]}")

    # Create pet agents
    agents = {}
    for pet in pets:
        # Preserve the source file name even when a character's animal type changes.
        pet_data_path = pet.source_path

        emotion_engine = EmotionEngine(
            baseline={
                "valence": pet.initial_emotion.valence,
                "arousal": pet.initial_emotion.arousal,
                "dominance": pet.initial_emotion.dominance,
                "trust": pet.initial_emotion.trust,
                "energy": pet.initial_emotion.energy,
            }
        )
        personality = PersonalityEngine(pet.personality, pet_data_path=pet_data_path)
        # Load persisted traits from file
        personality.load_traits()
        agent = PetAgent(
            character=pet,
            emotion_engine=emotion_engine,
            personality_engine=personality,
        )
        agents[pet.pet_id] = agent
        logger.info(f"  Created agent for {pet.name} ({pet.animal_type})")

    # Create orchestrator
    orchestrator = Orchestrator(agents=agents, broadcast_fn=broadcast)
    orchestrator.start()

    # Initialize TTS engine
    tts_engine = TTSEngine()
    logger.info("TTS engine initialized")

    logger.info("PetPal backend ready!")
    yield

    # Shutdown
    logger.info("Shutting down PetPal backend...")
    if orchestrator:
        orchestrator.stop()


app = FastAPI(title="PetPal Backend", version="0.1.0", lifespan=lifespan)

# CORS for Electron dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler to catch all unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )


@app.get("/health")
async def health_check():
    return {
        "service": "petpal",
        "status": "ok",
        "pets": list(orchestrator.agents.keys()) if orchestrator else [],
    }


# ==================== Memory API ====================

@app.get("/api/memory/stats/{pet_id}")
async def get_memory_stats(pet_id: str):
    """Get memory statistics for a pet."""
    try:
        memory = get_memory_manager()
        stats = memory.get_stats(pet_id)
        return stats
    except Exception as e:
        logger.error(f"Error getting memory stats: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/memory/episodes/{pet_id}")
async def get_memory_episodes(pet_id: str, limit: int = Query(20, ge=1, le=200)):
    """Get recent episodes for a pet."""
    try:
        memory = get_memory_manager()
        episodes = memory.store.get_recent_episodes(pet_id, limit=limit)
        return episodes
    except Exception as e:
        logger.error(f"Error getting memory episodes: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/memory/facts/{pet_id}")
async def get_memory_facts(pet_id: str, limit: int = Query(50, ge=1, le=500)):
    """Get atomic facts for a pet."""
    try:
        memory = get_memory_manager()
        facts = memory.store.get_facts(pet_id, limit=limit)
        return facts
    except Exception as e:
        logger.error(f"Error getting memory facts: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/memory/profile/{pet_id}")
async def get_user_profile(pet_id: str):
    """Get user profile for a pet."""
    try:
        memory = get_memory_manager()
        profile = memory.get_user_profile(pet_id)
        return profile
    except Exception as e:
        logger.error(f"Error getting user profile: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/memory/audit/{pet_id}")
async def get_audit_log(pet_id: str, limit: int = Query(50, ge=1, le=200)):
    """Get audit log for a pet's memory operations."""
    try:
        memory = get_memory_manager()
        audit = memory.store.get_audit_log(pet_id=pet_id, limit=limit)
        return audit
    except Exception as e:
        logger.error(f"Error getting audit log: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Relationship API ====================


@app.get("/api/agents/drives/{pet_id}")
async def get_agent_drives(pet_id: str):
    """Inspect one pet's local drive state for debugging and UI extensions."""
    if not orchestrator or pet_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail="Pet not found")
    return orchestrator.agents[pet_id].drives.snapshot()


@app.get("/api/agents/growth/{pet_id}")
async def get_agent_growth(pet_id: str):
    """Inspect one pet's durable local progression profile."""
    if not orchestrator or pet_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail="Pet not found")
    return get_store().get_pet_growth(pet_id)


@app.get("/api/relationships/{pet_id_1}/{pet_id_2}")
async def get_relationship(pet_id_1: str, pet_id_2: str):
    """Get relationship data between two pets."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not ready")
    try:
        store = get_store()
        rel = store.get_relationship(pet_id_1, pet_id_2)
        return rel
    except Exception as e:
        logger.error(f"Error getting relationship: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/relationships/all")
async def get_all_relationships():
    """Get all pet-to-pet relationships."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not ready")
    try:
        store = get_store()
        relationships = []
        pet_ids = list(orchestrator.agents.keys())
        for i, id1 in enumerate(pet_ids):
            for id2 in pet_ids[i + 1:]:
                rel = store.get_relationship(id1, id2)
                relationships.append(rel)
        return relationships
    except Exception as e:
        logger.error(f"Error getting all relationships: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==================== TTS API ====================


@app.post("/api/tts/synthesize")
async def synthesize_speech(
    text: str = Query(..., min_length=1, max_length=500),
    voice_id: str = Query("zh-CN-XiaoxiaoNeural", min_length=1, max_length=100),
    rate: str = Query("+0%", min_length=1, max_length=20),
    pitch: str = Query("+0Hz", min_length=1, max_length=20),
):
    """Synthesize text to speech audio.

    Returns MP3 audio bytes.
    """
    if not tts_engine:
        raise HTTPException(status_code=503, detail="TTS engine not ready")

    if not text or not text.strip():
        raise HTTPException(status_code=400, detail="text parameter is required")

    try:
        audio_data = await tts_engine.synthesize(text.strip(), voice_id, rate, pitch)
        return Response(content=audio_data, media_type="audio/mpeg")
    except RuntimeError as e:
        logger.warning(f"TTS synthesis failed: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"TTS synthesis error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tts/voices")
async def list_voices(language: str = "zh"):
    """List available TTS voices, optionally filtered by language."""
    if not tts_engine:
        raise HTTPException(status_code=503, detail="TTS engine not ready")

    try:
        voices = await tts_engine.get_available_voices(language)
        return {"voices": voices, "count": len(voices)}
    except RuntimeError as e:
        logger.warning(f"TTS voices list failed: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"TTS voices error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    logger.info(f"Client connected. Total: {len(connected_clients)}")

    try:
        while True:
            data = await websocket.receive_text()
            try:
                message = validate_client_message(json.loads(data))
                await handle_message(message)
            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON: {data[:100]}")
                await websocket.send_json({
                    "type": "protocol_error",
                    "message": "Invalid JSON payload",
                })
            except ValueError as e:
                logger.warning(f"Invalid client message: {e}")
                await websocket.send_json({
                    "type": "protocol_error",
                    "message": str(e),
                })
            except Exception as e:
                logger.error(f"Error handling message: {e}", exc_info=True)
                await websocket.send_json({
                    "type": "server_error",
                    "message": "The pet could not complete that request",
                })
    except WebSocketDisconnect:
        pass
    finally:
        if websocket in connected_clients:
            connected_clients.remove(websocket)
        logger.info(f"Client disconnected. Total: {len(connected_clients)}")


async def handle_message(message: ClientMessage):
    """Route incoming messages to the appropriate handler."""
    if not orchestrator:
        raise RuntimeError("Orchestrator not ready")

    msg_type = message.type

    if msg_type == "user_message":
        pet_id = message.petId
        if not pet_id or pet_id not in orchestrator.agents:
            raise ValueError("Unknown petId")
        agent = orchestrator.agents[pet_id]
        response = await agent.respond_to_user(message.text or "")
        get_store().reward_pet_growth(pet_id, "chat")
        await broadcast({
            "type": "pet_speak",
            "petId": pet_id,
            "text": response.text,
            "emotion": response.emotion,
        })
        # Also send emotion update
        await broadcast({
            "type": "emotion_update",
            "petId": pet_id,
            "emotion": agent.emotion_engine.get_state_dict(),
        })

    elif msg_type == "user_action":
        pet_id = message.petId
        action = message.action
        if not pet_id or pet_id not in orchestrator.agents:
            raise ValueError("Unknown petId")
        if not action:
            raise ValueError("action is required for user_action")
        agent = orchestrator.agents[pet_id]
        response = agent.handle_action(action)
        if action in GROWTH_EVENT_XP:
            get_store().reward_pet_growth(pet_id, action)
        if response:
            await broadcast({
                "type": "pet_speak",
                "petId": pet_id,
                "text": response.text,
                "emotion": response.emotion,
            })

    elif msg_type == "trigger_pet_convo":
        orchestrator.request_conversation(message.topic)

    else:
        logger.warning(f"Unknown message type: {msg_type}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=True,
    )
