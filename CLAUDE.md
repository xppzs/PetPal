# PetPal - AI Desk Pet Agent System

## Project Overview
Desktop pet agent system with animal appearances and human personalities.
Pets can interact with users and with each other autonomously.

## Architecture
- **Frontend**: Electron + React 19 + TypeScript + Vite
- **Backend**: Python FastAPI sidecar (started automatically by Electron)
- **Communication**: WebSocket on ws://127.0.0.1:8765/ws
- **LLM**: DashScope Qwen API (OpenAI-compatible)
- **Rendering**: CSS animations (MVP) -> PixiJS (Phase 2)

## Development

### Prerequisites
- Node.js 24+
- Python 3.11+
- DashScope API key (set in .env)

### Setup
```bash
npm install                          # Install frontend deps
pip install -r backend/requirements.txt  # Install backend deps
cp .env.example .env                 # Configure API keys
```

### Run
```bash
# Option 1: Use the dev script
scripts/dev.bat   # Windows
scripts/dev.sh    # Mac/Linux

# Option 2: Run separately
npm run dev:backend    # Terminal 1: Python backend
npm run dev:electron   # Terminal 2: Electron frontend
```

### Backend Only (for testing)
```bash
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8765 --reload
# Health check: http://127.0.0.1:8765/health
```

## Key Files
- `backend/agents/orchestrator.py` - Multi-pet conversation orchestrator (core innovation)
- `backend/agents/pet_agent.py` - Per-pet AI agent
- `backend/agents/emotion_engine.py` - 5-dimension emotion system
- `backend/agents/personality_engine.py` - Big Five personality + state machine
- `backend/llm/llm_client.py` - DashScope Qwen API client
- `backend/data/pets/` - Pet character definitions (JSON)
- `src/components/desktop/PetSprite.tsx` - Pet visual rendering
- `src/components/chat/ChatPanel.tsx` - Chat sidebar UI
- `electron/main.ts` - Electron entry point

## Characters
- **Cat (雪球)**: Tsundere personality, cold outside but warm inside
- **Dog (旺财)**: Enthusiastic and loyal, always happy to see the owner

## Environment Variables
- `DASHSCOPE_API_KEY` - Required for LLM calls
- `DASHSCOPE_MODEL` - Default: qwen-max
- `BACKEND_PORT` - Default: 8765

## Tech Decisions
- Local-first with optional cloud LLM
- SQLite + ChromaDB for memory (Phase 3)
- BGE-small-zh-v1.5 for embeddings (Phase 3)
- Edge TTS for voice (Phase 4)
