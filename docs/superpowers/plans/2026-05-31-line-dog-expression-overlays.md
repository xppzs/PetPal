# Line Dog Expression Overlays Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add small CSS/SVG mood overlays for five existing line-dog emotions without replacing the current GIF assets or cluttering the desktop.

**Architecture:** Add a pure emotion-to-overlay mapper, a decorative React renderer, and focused CSS animations. Keep motion priority in the mapper so `PetSprite.tsx` only composes the mapped overlay beside its existing avatar.

**Tech Stack:** React 19, TypeScript, CSS animations, Node test runner, Python unittest.

---

### Task 1: Pure Expression Mapping

**Files:**
- Create: `src/components/desktop/petExpression.ts`
- Create: `tests/petExpression.test.ts`

- [ ] **Step 1: Write failing mapping tests**

Assert `excited`, `sleepy`, `anxious`, `angry`, and `bored` map to stable overlay
keys. Assert unsupported labels return `null`. Assert dragged and interacting
pets suppress the overlay.

- [ ] **Step 2: Run focused Node tests**

Run: `node --test tests/petExpression.test.ts`

Expected: FAIL because the module does not exist.

- [ ] **Step 3: Implement the pure mapper**

Define:

```ts
export type PetExpressionOverlay =
  | 'excited'
  | 'sleepy'
  | 'anxious'
  | 'angry'
  | 'bored'

export function getPetExpressionOverlay(
  primaryEmotion: string,
  motionPhase: MotionPhase,
): PetExpressionOverlay | null
```

Return `null` for `dragged`, `interacting`, empty, and unsupported values.

- [ ] **Step 4: Run focused Node tests**

Run: `node --test tests/petExpression.test.ts`

Expected: PASS.

### Task 2: Decorative Overlay Renderer

**Files:**
- Create: `src/components/desktop/PetExpressionOverlay.tsx`
- Modify: `src/components/desktop/PetSprite.tsx`
- Modify: `tests/test_frontend_line_dogs.py`

- [ ] **Step 1: Write failing source-level renderer test**

Assert `PetSprite.tsx` calls `getPetExpressionOverlay`, renders
`PetExpressionOverlay`, and the overlay renderer uses `aria-hidden`.

- [ ] **Step 2: Run focused Python test**

Run: `python -m unittest tests.test_frontend_line_dogs`

Expected: FAIL because the renderer and wiring are absent.

- [ ] **Step 3: Add the renderer and compose it in the sprite**

Render:

```tsx
<PetExpressionOverlay overlay={expressionOverlay} />
```

Use small inline SVG shapes for sparkle, drop, and anger marks. Use short text
for `Zzz` and ellipsis. Return `null` when `overlay` is `null`.

- [ ] **Step 4: Run focused checks**

Run: `python -m unittest tests.test_frontend_line_dogs`

Run: `npx tsc --noEmit`

Expected: PASS.

### Task 3: Ambient Styling and Reduced Motion

**Files:**
- Modify: `src/styles/global.css`
- Modify: `tests/test_frontend_line_dogs.py`

- [ ] **Step 1: Write failing CSS source-level test**

Assert `.pet-expression-overlay`, `pointer-events: none`, emotion-specific
classes, and `@media (prefers-reduced-motion: reduce)` exist.

- [ ] **Step 2: Run focused Python test**

Run: `python -m unittest tests.test_frontend_line_dogs`

Expected: FAIL because overlay CSS is absent.

- [ ] **Step 3: Add overlay CSS**

Position symbols near the top-right avatar edge, add restrained
emotion-specific colors and keyframes, and disable overlay animation inside the
reduced-motion media query.

- [ ] **Step 4: Run focused checks**

Run: `python -m unittest tests.test_frontend_line_dogs`

Run: `npx tsc --noEmit`

Expected: PASS.

### Task 4: Documentation and Verification

**Files:**
- Modify: `README.md`
- Modify: `docs/research/2026-05-31-desktop-pet-agent-research.md`

- [ ] **Step 1: Document lightweight expression overlays**

Describe the five ambient symbols and state that current GIF assets remain the
primary visual identity.

- [ ] **Step 2: Run full verification**

Run: `python -m unittest discover -s tests -p "test_*.py"`

Run: `cd backend && python -m pytest`

Run: `node --test tests/*.test.ts`

Run: `npx tsc --noEmit`

Run: `npx vite build`

Run: `git diff --check`

Expected: all commands exit 0. Existing Node module-type warnings may remain.

- [ ] **Step 3: Run internal pre-commit review**

Review overlay mapping priority, pointer transparency, reduced motion, SVG
semantics, diff scope, and staged file list. CodeRabbit CLI is unavailable on
this Windows environment and must not be represented as the source of this
review.

- [ ] **Step 4: Commit C**

```bash
git add src tests README.md docs
git commit -m "feat: add ambient line dog expression overlays"
```
