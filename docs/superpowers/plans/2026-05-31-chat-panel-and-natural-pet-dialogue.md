# Chat Panel And Natural Pet Dialogue Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Trigger existing multi-agent dialogue after natural line-dog meetings and restyle the chat surfaces to match the warm line-dog visual language.

**Architecture:** Keep the backend orchestrator authoritative. Add a small frontend cooldown helper, emit one meeting callback from `DesktopCanvas`, and let `App` send the existing queued `trigger_pet_convo` protocol message. Restyle the existing chat components and pass a pet-name map into message bubbles without adding persistent desktop labels.

**Tech Stack:** React 19, TypeScript, Zustand, Electron renderer WebSocket protocol, Node test runner, Python source regression tests.

---

## File Structure

- Create `src/components/desktop/petDialogue.ts`: pure helper for low-frequency meeting dialogue requests.
- Modify `src/components/desktop/DesktopCanvas.tsx`: emit `onPetsMeet` once per eligible meeting.
- Modify `src/App.tsx`: send the existing `trigger_pet_convo` message and pass pet names into the chat panel.
- Modify `src/components/chat/ChatPanel.tsx`: render a warm line-dog header and pass pet names into bubbles.
- Modify `src/components/chat/ChatBubble.tsx`: render pet and target labels with paper-like bubbles.
- Modify `src/components/chat/ChatInput.tsx`: align input styling with the warm panel.
- Modify `src/styles/global.css`: align transient desktop reply bubbles with the same visual language.
- Create `tests/petDialogue.test.ts`: unit coverage for the meeting dialogue cooldown helper.
- Modify `tests/test_frontend_line_dogs.py`: static integration regressions for wiring and visual requirements.

### Task 1: Natural Meeting Dialogue Cooldown

**Files:**
- Create: `src/components/desktop/petDialogue.ts`
- Create: `tests/petDialogue.test.ts`

- [ ] **Step 1: Write the failing cooldown tests**

Add tests proving that the first meeting may request dialogue, a meeting inside
the cooldown is rejected, and a meeting at the cooldown boundary is allowed.

- [ ] **Step 2: Run the focused Node test and verify RED**

Run: `node --test tests/petDialogue.test.ts`

Expected: FAIL because `petDialogue.ts` does not exist.

- [ ] **Step 3: Implement the minimal pure helper**

Export `PET_DIALOGUE_REQUEST_COOLDOWN_MS = 60000` and
`shouldRequestPetDialogue(now, cooldownUntil)`.

- [ ] **Step 4: Run the focused Node test and verify GREEN**

Run: `node --test tests/petDialogue.test.ts`

Expected: PASS.

### Task 2: Connect Visual Meetings To Existing Dialogue

**Files:**
- Modify: `src/components/desktop/DesktopCanvas.tsx`
- Modify: `src/App.tsx`
- Modify: `tests/test_frontend_line_dogs.py`

- [ ] **Step 1: Write failing static regressions**

Assert that `DesktopCanvas` accepts `onPetsMeet`, uses the pure cooldown helper,
stores an independent dialogue-request cooldown, and invokes the callback when
an interaction begins. Assert that `App` sends `{ type: 'trigger_pet_convo' }`
from its meeting handler.

- [ ] **Step 2: Run the focused Python regression and verify RED**

Run: `python -m unittest tests.test_frontend_line_dogs`

Expected: FAIL because the callback wiring is absent.

- [ ] **Step 3: Implement the minimal connection**

Add `onPetsMeet` to `DesktopCanvasProps`, track
`dialogueRequestCooldownUntilRef`, invoke `onPetsMeet()` only when
`shouldRequestPetDialogue` allows it, and pass a memoized meeting handler from
`App`.

- [ ] **Step 4: Run focused regressions and TypeScript compilation**

Run:

```powershell
python -m unittest tests.test_frontend_line_dogs
npx tsc --noEmit
```

Expected: PASS.

### Task 3: Warm Line-Dog Chat Surfaces

**Files:**
- Modify: `src/App.tsx`
- Modify: `src/components/chat/ChatPanel.tsx`
- Modify: `src/components/chat/ChatBubble.tsx`
- Modify: `src/components/chat/ChatInput.tsx`
- Modify: `src/styles/global.css`
- Modify: `tests/test_frontend_line_dogs.py`

- [ ] **Step 1: Write failing static regressions**

Assert that `App` passes a pet-name map, `ChatPanel` renders a line-dog GIF,
`ChatBubble` renders pet labels and pet-to-pet target labels, the panel exposes
a Chinese accessible close label, and desktop reply styles use the warm palette.

- [ ] **Step 2: Run the focused Python regression and verify RED**

Run: `python -m unittest tests.test_frontend_line_dogs`

Expected: FAIL because the current generic chat UI lacks these elements.

- [ ] **Step 3: Implement the warm card restyle**

Use existing line-dog idle GIF assets, coral `#f47f78`, ivory `#fffaf0`, thin
warm borders, and layered shadows. Keep auto-scroll, text submission, closing,
and mouse passthrough behavior unchanged.

- [ ] **Step 4: Run focused regressions and TypeScript compilation**

Run:

```powershell
python -m unittest tests.test_frontend_line_dogs
npx tsc --noEmit
```

Expected: PASS.

### Task 4: Full Verification And Review

**Files:**
- Verify all modified files

- [ ] **Step 1: Run the complete automated suite**

Run:

```powershell
python -m unittest discover -s tests -p 'test_*.py'
node --test tests/*.test.ts
cd backend
python -m pytest
cd ..
npx tsc --noEmit
npx vite build
python -m py_compile backend\main.py backend\agents\orchestrator.py
git diff --check
```

- [ ] **Step 2: Review the final diff**

Confirm that no new backend dialogue engine was introduced, no persistent dog
labels appear on the desktop, and the meeting callback cannot spam WebSocket
requests.

- [ ] **Step 3: Commit the implementation**

```powershell
git add --all
git diff --cached --check
git commit -m "feat: trigger natural pet dialogue and polish chat"
```
