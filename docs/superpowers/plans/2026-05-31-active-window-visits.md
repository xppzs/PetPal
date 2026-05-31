# Active Window Visits Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let resting line dogs occasionally visit the bottom edge of the active external window using rectangle-only desktop awareness.

**Architecture:** Add a Windows-only foreground rectangle probe in Electron, expose a read-only IPC bridge, and extend the existing pet motion state machine with a temporary `visiting_window` phase. Keep target selection and probability logic pure and separately tested.

**Tech Stack:** Electron 33, TypeScript, PowerShell Win32 interop, React 19, Node test runner, Python unittest.

---

### Task 1: Rectangle Sanitization

**Files:**
- Create: `electron/activeWindow.ts`
- Create: `tests/activeWindow.test.ts`

- [x] **Step 1: Write failing sanitization tests**

Assert valid rectangles are normalized and invalid, invisible, minimized,
PetPal-owned, and non-Windows samples return `null`.

- [x] **Step 2: Run focused Node tests**

Run: `node --test tests/activeWindow.test.ts`

Expected: FAIL because the module does not exist.

- [x] **Step 3: Implement pure sanitization and Windows probe**

Define `sanitizeActiveWindowBounds(sample, petpalPid, platform)` and
`getActiveWindowBounds()`. The PowerShell script prints rectangle JSON only after
performing internal PID filtering.

- [x] **Step 4: Run focused Node tests**

Run: `node --test tests/activeWindow.test.ts`

Expected: PASS.

### Task 2: IPC Privacy Bridge

**Files:**
- Modify: `electron/ipc.ts`
- Modify: `electron/preload.ts`
- Modify: `tests/test_frontend_line_dogs.py`

- [x] **Step 1: Write failing source-level regression test**

Assert the read-only bridge exists and the renderer bridge returns rectangle
bounds only.

- [x] **Step 2: Run focused Python test**

Run: `python -m unittest tests.test_frontend_line_dogs`

Expected: FAIL because the bridge is absent.

- [x] **Step 3: Wire IPC and preload**

Expose `desktop:getActiveWindowBounds` and
`electronAPI.getActiveWindowBounds(): Promise<Electron.Rectangle | null>`.

- [x] **Step 4: Run focused test and TypeScript**

Run: `python -m unittest tests.test_frontend_line_dogs`

Run: `npx tsc --noEmit`

Expected: PASS.

### Task 3: Visit Target Helpers

**Files:**
- Create: `src/components/desktop/windowVisit.ts`
- Create: `tests/windowVisit.test.ts`

- [x] **Step 1: Write failing pure helper tests**

Assert targets use the window bottom edge, stay inside the viewport, and reject
tiny windows. Assert probability and 2-5 second duration bounds.

- [x] **Step 2: Run focused Node tests**

Run: `node --test tests/windowVisit.test.ts`

Expected: FAIL because the helper module does not exist.

- [x] **Step 3: Implement pure helpers**

Define `createWindowVisitDuration`, `shouldAttemptWindowVisit`, and
`createWindowVisitTarget`.

- [x] **Step 4: Run focused Node tests**

Run: `node --test tests/windowVisit.test.ts`

Expected: PASS.

### Task 4: Pet Motion Integration

**Files:**
- Modify: `src/components/desktop/petMotion.ts`
- Modify: `src/components/desktop/PetSprite.tsx`
- Modify: `tests/test_frontend_line_dogs.py`

- [x] **Step 1: Write failing source-level regression test**

Assert the sprite declares `visiting_window`, requests active bounds only from a
resting phase, and returns to the normal perimeter.

- [x] **Step 2: Run focused Python test**

Run: `python -m unittest tests.test_frontend_line_dogs`

Expected: FAIL because visit integration is absent.

- [x] **Step 3: Integrate temporary visits**

Probe at most every 15 seconds while resting. On a successful probabilistic
attempt, move toward the visit target, wait 2-5 seconds, then reuse the existing
returning phase.

- [x] **Step 4: Run focused checks**

Run: `python -m unittest tests.test_frontend_line_dogs`

Run: `npx tsc --noEmit`

Expected: PASS.

### Task 5: Documentation and Verification

**Files:**
- Modify: `README.md`
- Modify: `docs/research/2026-05-31-desktop-pet-agent-research.md`

- [x] **Step 1: Document rectangle-only privacy boundary**

Describe active-window visits and explicitly list excluded sensitive fields.

- [x] **Step 2: Run full verification**

Run: `python -m unittest discover -s tests -p "test_*.py"`

Run: `cd backend && python -m pytest`

Run: `node --test tests/*.test.ts`

Run: `npx tsc --noEmit`

Run: `npx vite build`

Expected: all commands exit 0.

- [ ] **Step 3: Commit B**

```bash
git add electron src tests README.md docs
git commit -m "feat: add privacy-safe active window visits"
```
