# Persistent Pet Growth Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add durable XP, levels, and interaction statistics for each PetPal line dog, rendered only in the on-demand Settings panel.

**Architecture:** Keep progression rules pure in `backend/agents/growth.py`, persist one profile per pet in SQLite, award XP from existing message/action routes, and expose a read-only HTTP endpoint. Add a focused React `GrowthViewer` that fetches only while its Settings tab is open.

**Tech Stack:** Python 3.11, SQLite, FastAPI, React 19, TypeScript, unittest, Node test runner.

---

### Task 1: Pure Growth Rules

**Files:**
- Create: `backend/agents/growth.py`
- Test: `tests/test_pet_growth.py`

- [ ] **Step 1: Write failing tests for thresholds and rewards**

Test level derivation at XP boundaries and reject unknown event names.

- [ ] **Step 2: Run the focused test**

Run: `python -m unittest tests.test_pet_growth.GrowthRuleTests`

Expected: FAIL because `agents.growth` does not exist.

- [ ] **Step 3: Implement minimal pure helpers**

Define `GROWTH_EVENT_XP`, `level_for_xp(xp)`, and `reward_for_event(event)`.
Use a monotonic formula where level 1 starts at 0 XP and each next level
requires `100 * level` additional XP.

- [ ] **Step 4: Run focused tests**

Run: `python -m unittest tests.test_pet_growth.GrowthRuleTests`

Expected: PASS.

### Task 2: SQLite Growth Profile

**Files:**
- Modify: `backend/memory/sqlite_store.py`
- Test: `tests/test_pet_growth.py`

- [ ] **Step 1: Write failing persistence tests**

Create an isolated temporary SQLite store, read a fresh profile, reward play twice,
and reopen the store. Assert XP, level, interaction total, event counter, and
timestamps persist.

- [ ] **Step 2: Run focused persistence tests**

Run: `python -m unittest tests.test_pet_growth.SQLiteGrowthStoreTests`

Expected: FAIL because growth storage methods do not exist.

- [ ] **Step 3: Implement the growth table and methods**

Add a `pet_growth` table with `pet_id`, `xp`, `interaction_count`,
`event_counts_json`, `created_at`, and `last_interaction_at`. Add
`get_pet_growth(pet_id)` and `reward_pet_growth(pet_id, event)`.

- [ ] **Step 4: Run focused persistence tests**

Run: `python -m unittest tests.test_pet_growth.SQLiteGrowthStoreTests`

Expected: PASS.

### Task 3: Backend Rewards and API

**Files:**
- Modify: `backend/main.py`
- Test: `tests/test_pet_growth.py`

- [ ] **Step 1: Write failing route and handler tests**

Assert `GET /api/agents/growth/{pet_id}` returns 404 for unknown pets and a
profile for a known pet. Exercise `user_action` and `user_message` handlers with
lightweight agents and assert the expected rewards are sent to storage.

- [ ] **Step 2: Run focused backend tests**

Run: `python -m unittest tests.test_pet_growth.BackendGrowthTests`

Expected: FAIL because the route and rewards are not wired.

- [ ] **Step 3: Wire route and rewards**

Expose the read-only endpoint, reward valid actions after `handle_action`, and
reward a user message after `respond_to_user`.

- [ ] **Step 4: Run focused backend tests**

Run: `python -m unittest tests.test_pet_growth.BackendGrowthTests`

Expected: PASS.

### Task 4: On-Demand Settings Viewer

**Files:**
- Create: `src/components/settings/GrowthViewer.tsx`
- Modify: `src/components/settings/SettingsPanel.tsx`
- Modify: `tests/test_frontend_line_dogs.py`

- [ ] **Step 1: Write failing frontend regression test**

Assert Settings declares a `growth` tab and renders `GrowthViewer`, while the
viewer fetches `/api/agents/growth/` only inside its mounted component.

- [ ] **Step 2: Run focused frontend test**

Run: `python -m unittest tests.test_frontend_line_dogs`

Expected: FAIL because the Growth tab does not exist.

- [ ] **Step 3: Implement the viewer**

Fetch profiles for the two configured pets on mount. Render loading, inline error,
and compact cards with level, XP, total interactions, and per-event counts.

- [ ] **Step 4: Run frontend and TypeScript tests**

Run: `python -m unittest tests.test_frontend_line_dogs`

Run: `npx tsc --noEmit`

Expected: PASS.

### Task 5: Documentation and Verification

**Files:**
- Modify: `README.md`
- Modify: `docs/research/2026-05-31-desktop-pet-agent-research.md`

- [ ] **Step 1: Document growth profiles**

Update feature documentation and record the Buddy-inspired progression choice.

- [ ] **Step 2: Run complete verification**

Run: `python -m unittest discover -s tests -p "test_*.py"`

Run: `cd backend && python -m pytest`

Run: `node --test tests/*.test.ts`

Run: `npx tsc --noEmit`

Run: `npx vite build`

Expected: all commands exit 0.

- [ ] **Step 3: Commit the slice**

```bash
git add backend src tests README.md docs
git commit -m "feat: add persistent pet growth profiles"
```
