# Adaptive Bubbles And Group Chat Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add readable desktop reply bubbles, a durable three-party group chat, and configurable randomized automatic pet-chat frequency.

**Architecture:** SQLite remains the source of truth for durable group messages and backend settings. The FastAPI sidecar owns natural group responses and randomized scheduling. The renderer keeps a bounded group transcript and unread count, then presents private and group conversations through one tabbed panel.

**Tech Stack:** Python 3.11, SQLite, FastAPI, Pydantic, React 19, TypeScript, Zustand, WebSocket.

---

### Task 1: Persist Group Messages And Pet Chat Frequency

**Files:**
- Modify: `backend/memory/sqlite_store.py`
- Create: `tests/test_group_chat.py`

- [ ] Write failing SQLite tests for group-message ordering, durable reopen, default frequency `2.5`, valid update, and invalid range rejection.
- [ ] Run `python -m pytest tests/test_group_chat.py -q` and confirm the new tests fail because the store methods do not exist.
- [ ] Add `group_messages` and `app_settings` tables plus `save_group_message`, `get_recent_group_messages`, `get_pet_chat_frequency`, and `set_pet_chat_frequency`.
- [ ] Run `python -m pytest tests/test_group_chat.py -q` and confirm the store tests pass.

### Task 2: Add Randomized Scheduling And Natural Group Replies

**Files:**
- Modify: `backend/agents/orchestrator.py`
- Modify: `backend/main.py`
- Modify: `backend/models/conversation.py`
- Modify: `tests/test_group_chat.py`
- Modify: `tests/test_backend_resilience.py`

- [ ] Write failing tests for randomized interval bounds, disabled scheduling, normalized `group_user_message`, frequency API validation, and persisted group broadcasts.
- [ ] Run the focused Python tests and confirm the failures describe missing behavior.
- [ ] Replace the fixed autonomous timer with rate-derived randomized intervals while preserving manual triggers.
- [ ] Add group-user-message handling: store the user turn, choose one available dog, broadcast its persisted reply, and optionally let the second dog join after a randomized delay.
- [ ] Store autonomous pet-to-pet turns in the same durable group transcript and seed shared memory for both pets.
- [ ] Expose `GET` and `PUT /api/settings/pet-chat-frequency`; send `group_chat_history` when a WebSocket connects.
- [ ] Run the focused Python tests and confirm they pass.

### Task 3: Add Renderer Group State And Protocol Validation

**Files:**
- Modify: `src/types/chat.ts`
- Modify: `src/types/wsProtocol.ts`
- Modify: `src/hooks/wsProtocolValidation.ts`
- Modify: `src/stores/chatStore.ts`
- Create: `tests/groupChatStore.test.ts`
- Modify: `tests/wsProtocolValidation.test.ts`

- [ ] Write failing Node tests for bounded group history, unread increments and reset, and group protocol payload validation.
- [ ] Run the focused Node tests and confirm they fail because the group APIs do not exist.
- [ ] Add `GroupChatMessage`, group WebSocket message types, strict validation, and Zustand group-history actions.
- [ ] Run the focused Node tests and confirm they pass.

### Task 4: Build Unified Chat Tabs, Frequency Setting, And Adaptive Bubble

**Files:**
- Modify: `src/App.tsx`
- Modify: `src/components/chat/ChatPanel.tsx`
- Modify: `src/components/chat/ChatBubble.tsx`
- Modify: `src/components/settings/SettingsPanel.tsx`
- Modify: `src/styles/global.css`
- Create: `src/components/settings/petChatFrequency.ts`
- Create: `tests/petChatFrequency.test.ts`
- Create: `tests/adaptiveBubbleStyles.test.ts`

- [ ] Write failing Node tests for frequency labels and CSS bubble constraints.
- [ ] Run the focused Node tests and confirm they fail because helpers and adaptive styles are missing.
- [ ] Route incoming group history/messages into the store, add unread badge behavior, and send `group_user_message` from the group tab.
- [ ] Refactor the chat panel into `群聊 / 团子 / 麦麦` tabs while preserving dog-click private chat entry.
- [ ] Add settings UI that reads and updates the backend frequency endpoint.
- [ ] Update bubble CSS with readable intrinsic sizing, bounded width, and natural wrapping.
- [ ] Run focused Node tests, `npx tsc --noEmit`, and the full Python suite.

### Task 5: Full Verification And Review

**Files:**
- Review all modified files.

- [ ] Run `node --experimental-strip-types --test tests/*.test.ts`.
- [ ] Run `python -m pytest`.
- [ ] Run `npx tsc --noEmit`.
- [ ] Run `npm run build`.
- [ ] Run CodeRabbit over the implementation diff and address actionable issues.
- [ ] Re-run verification after review fixes.
