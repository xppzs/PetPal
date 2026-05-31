# Edge Patrol Desktop Pets Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make both line-dog pets patrol the screen perimeter, rotate along edges, remain draggable with a dedicated animation, return to the nearest edge after release, and briefly interact when they meet.

**Architecture:** Keep movement local to the React frontend. Add pure TypeScript geometry and interaction helpers, then let each `PetSprite` own its movement state while `DesktopCanvas` coordinates two-pet meetings. Reuse the downloaded transparent GIF pack and add only the missing drag and interaction assets.

**Tech Stack:** React 19, TypeScript, Electron transparent window, Node 24 built-in test runner, Python `unittest`, Vite.

---

## File Map

- Create: `src/components/desktop/petMotion.ts`
  - Pure screen-perimeter geometry, clamping, nearest-edge, and interpolation helpers.
- Create: `src/components/desktop/petInteraction.ts`
  - Pure meeting eligibility rule.
- Create: `tests/petMotion.test.ts`
  - Node 24 unit tests for screen-edge geometry and interaction eligibility.
- Modify: `src/components/desktop/LineDogAvatar.tsx`
  - Adds `patrol`, `drag`, and `interact` GIF mappings.
- Modify: `src/components/desktop/PetSprite.tsx`
  - Adds local motion state machine, edge rotation, drag animation, and return-to-edge behavior.
- Modify: `src/components/desktop/DesktopCanvas.tsx`
  - Tracks motion snapshots and coordinates shared meetings with cooldown.
- Modify: `tests/test_frontend_line_dogs.py`
  - Locks the new GIF mappings and integration points.
- Modify: `public/line-dogs/ATTRIBUTION.md`
  - Records the two newly selected upstream GIF files.
- Add binary: `public/line-dogs/shared/drag.gif`
  - Selected from upstream `assets/gif/drag/drag_01.gif`.
- Add binary: `public/line-dogs/shared/interact.gif`
  - Selected from upstream `assets/gif/greet/greet_08.gif`.

The project directory has no `.git` metadata. Skip commit commands during execution and treat each task ending as a local verification checkpoint.

### Task 1: Lock And Add Shared GIF Assets

**Files:**
- Modify: `tests/test_frontend_line_dogs.py`
- Add binary: `public/line-dogs/shared/drag.gif`
- Add binary: `public/line-dogs/shared/interact.gif`
- Modify: `public/line-dogs/ATTRIBUTION.md`

- [ ] **Step 1: Write the failing asset regression test**

Add this method to `FrontendLineDogRegressionTests`:

```python
    def test_patrol_drag_and_interaction_assets_exist(self):
        shared_assets = ("drag", "interact")
        for state in shared_assets:
            asset = ROOT / "public" / "line-dogs" / "shared" / f"{state}.gif"
            self.assertTrue(asset.is_file(), asset)

        for state in ("patrol", "drag", "interact"):
            self.assertRegex(
                self.avatar,
                re.compile(rf"\b{state}: ['\"]/line-dogs/"),
            )
```

- [ ] **Step 2: Run the Python test to verify it fails**

Run:

```powershell
python -m unittest tests/test_frontend_line_dogs.py -v
```

Expected: FAIL because `public/line-dogs/shared/drag.gif`,
`public/line-dogs/shared/interact.gif`, and the mappings do not exist yet.

- [ ] **Step 3: Copy the selected personal-use assets**

Run:

```powershell
$source = Join-Path $env:TEMP 'petpal-research-zyc99-line-dog-20260531\assets\gif'
$target = 'public\line-dogs\shared'
New-Item -ItemType Directory -Path $target -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $source 'drag\drag_01.gif') -Destination (Join-Path $target 'drag.gif')
Copy-Item -LiteralPath (Join-Path $source 'greet\greet_08.gif') -Destination (Join-Path $target 'interact.gif')
```

- [ ] **Step 4: Add the GIF mappings**

In `src/components/desktop/LineDogAvatar.tsx`, extend the visual state:

```ts
export type LineDogVisualState =
  | 'idle'
  | 'patrol'
  | 'speak'
  | 'happy'
  | 'sad'
  | 'think'
  | 'blink'
  | 'drag'
  | 'interact'
```

Replace `AnimationState` and the animation map with:

```ts
type AnimationState = Exclude<LineDogVisualState, 'blink'>

const animations: Record<PetName, Record<AnimationState, string>> = {
  tuanzai: {
    idle: '/line-dogs/tuanzai/idle.gif',
    patrol: '/line-dogs/tuanzai/happy.gif',
    speak: '/line-dogs/tuanzai/speak.gif',
    happy: '/line-dogs/tuanzai/happy.gif',
    sad: '/line-dogs/tuanzai/sad.gif',
    think: '/line-dogs/tuanzai/think.gif',
    drag: '/line-dogs/shared/drag.gif',
    interact: '/line-dogs/shared/interact.gif',
  },
  maimai: {
    idle: '/line-dogs/maimai/idle.gif',
    patrol: '/line-dogs/maimai/idle.gif',
    speak: '/line-dogs/maimai/speak.gif',
    happy: '/line-dogs/maimai/happy.gif',
    sad: '/line-dogs/maimai/sad.gif',
    think: '/line-dogs/maimai/think.gif',
    drag: '/line-dogs/shared/drag.gif',
    interact: '/line-dogs/shared/interact.gif',
  },
}
```

- [ ] **Step 5: Record the new upstream sources**

Append to the table in `public/line-dogs/ATTRIBUTION.md`:

```markdown
| `shared/drag.gif` | `assets/gif/drag/drag_01.gif` |
| `shared/interact.gif` | `assets/gif/greet/greet_08.gif` |
```

- [ ] **Step 6: Run the test to verify it passes**

Run:

```powershell
python -m unittest tests/test_frontend_line_dogs.py -v
```

Expected: all frontend line-dog regression tests pass.

### Task 2: Implement Pure Screen-Edge Geometry

**Files:**
- Create: `tests/petMotion.test.ts`
- Create: `src/components/desktop/petMotion.ts`

- [ ] **Step 1: Write the failing Node unit tests**

Create `tests/petMotion.test.ts`:

```ts
import assert from 'node:assert/strict'
import test from 'node:test'
import {
  advanceDistance,
  clampPosition,
  nearestPerimeterPoint,
  normalizeDistance,
  placementAtDistance,
} from '../src/components/desktop/petMotion.ts'

const viewport = { width: 500, height: 400 }
const options = { padding: 10, spriteSize: 100 }

test('places a pet on each edge with the matching rotation', () => {
  assert.deepEqual(placementAtDistance(0, viewport, options), {
    position: { x: 10, y: 290 }, edge: 'bottom', rotation: 0, distance: 0,
  })
  assert.equal(placementAtDistance(380, viewport, options).edge, 'right')
  assert.equal(placementAtDistance(380, viewport, options).rotation, -90)
  assert.equal(placementAtDistance(660, viewport, options).edge, 'top')
  assert.equal(placementAtDistance(660, viewport, options).rotation, 180)
  assert.equal(placementAtDistance(1040, viewport, options).edge, 'left')
  assert.equal(placementAtDistance(1040, viewport, options).rotation, 90)
})

test('normalizes negative and oversized perimeter distances', () => {
  assert.equal(normalizeDistance(-1, 10), 9)
  assert.equal(normalizeDistance(11, 10), 1)
  assert.equal(advanceDistance(9, 3, 1, 10), 2)
  assert.equal(advanceDistance(1, 3, -1, 10), 8)
})

test('finds the nearest edge after a drag release', () => {
  assert.deepEqual(nearestPerimeterPoint({ x: 200, y: 270 }, viewport, options), {
    position: { x: 200, y: 290 }, edge: 'bottom', rotation: 0, distance: 190,
  })
})

test('clamps dragged pets inside the visible viewport', () => {
  assert.deepEqual(clampPosition({ x: -20, y: 900 }, viewport, options), {
    x: 10, y: 290,
  })
})
```

- [ ] **Step 2: Run the tests to verify they fail**

Run:

```powershell
node --test tests/petMotion.test.ts
```

Expected: FAIL with module-not-found for `petMotion.ts`.

- [ ] **Step 3: Implement the pure helpers**

Create `src/components/desktop/petMotion.ts`:

```ts
export type Edge = 'bottom' | 'right' | 'top' | 'left'
export type MotionPhase = 'resting' | 'patrolling' | 'dragged' | 'returning' | 'interacting'

export interface Position { x: number; y: number }
export interface Viewport { width: number; height: number }
export interface MotionOptions { padding: number; spriteSize: number }
export interface EdgePlacement {
  position: Position
  edge: Edge
  rotation: number
  distance: number
}
export interface PetMotionSnapshot extends EdgePlacement {
  petId: string
  phase: MotionPhase
}

export const DEFAULT_MOTION_OPTIONS: MotionOptions = { padding: 8, spriteSize: 140 }

function bounds(viewport: Viewport, options: MotionOptions) {
  const left = options.padding
  const top = options.padding
  const right = Math.max(left, viewport.width - options.spriteSize - options.padding)
  const bottom = Math.max(top, viewport.height - options.spriteSize - options.padding)
  return { left, top, right, bottom, width: right - left, height: bottom - top }
}

export function perimeterLength(viewport: Viewport, options = DEFAULT_MOTION_OPTIONS) {
  const { width, height } = bounds(viewport, options)
  return 2 * (width + height)
}

export function normalizeDistance(distance: number, perimeter: number) {
  if (perimeter <= 0 || !Number.isFinite(distance)) return 0
  return ((distance % perimeter) + perimeter) % perimeter
}

export function placementAtDistance(distance: number, viewport: Viewport, options = DEFAULT_MOTION_OPTIONS): EdgePlacement {
  const box = bounds(viewport, options)
  const perimeter = perimeterLength(viewport, options)
  const normalized = normalizeDistance(distance, perimeter)
  if (normalized <= box.width) return { position: { x: box.left + normalized, y: box.bottom }, edge: 'bottom', rotation: 0, distance: normalized }
  if (normalized <= box.width + box.height) return { position: { x: box.right, y: box.bottom - (normalized - box.width) }, edge: 'right', rotation: -90, distance: normalized }
  if (normalized <= 2 * box.width + box.height) return { position: { x: box.right - (normalized - box.width - box.height), y: box.top }, edge: 'top', rotation: 180, distance: normalized }
  return { position: { x: box.left, y: box.top + (normalized - 2 * box.width - box.height) }, edge: 'left', rotation: 90, distance: normalized }
}

export function advanceDistance(distance: number, amount: number, direction: 1 | -1, perimeter: number) {
  return normalizeDistance(distance + amount * direction, perimeter)
}

export function clampPosition(position: Position, viewport: Viewport, options = DEFAULT_MOTION_OPTIONS): Position {
  const box = bounds(viewport, options)
  return { x: Math.min(box.right, Math.max(box.left, position.x)), y: Math.min(box.bottom, Math.max(box.top, position.y)) }
}

export function nearestPerimeterPoint(position: Position, viewport: Viewport, options = DEFAULT_MOTION_OPTIONS): EdgePlacement {
  const box = bounds(viewport, options)
  const point = clampPosition(position, viewport, options)
  const candidates = [
    { position: { x: point.x, y: box.bottom }, edge: 'bottom' as const, rotation: 0, distance: point.x - box.left, gap: Math.abs(point.y - box.bottom) },
    { position: { x: box.right, y: point.y }, edge: 'right' as const, rotation: -90, distance: box.width + box.bottom - point.y, gap: Math.abs(point.x - box.right) },
    { position: { x: point.x, y: box.top }, edge: 'top' as const, rotation: 180, distance: box.width + box.height + box.right - point.x, gap: Math.abs(point.y - box.top) },
    { position: { x: box.left, y: point.y }, edge: 'left' as const, rotation: 90, distance: 2 * box.width + box.height + point.y - box.top, gap: Math.abs(point.x - box.left) },
  ]
  const nearest = candidates.reduce((best, candidate) => candidate.gap < best.gap ? candidate : best)
  const { gap: _gap, ...placement } = nearest
  return placement
}

export function lerpPosition(from: Position, to: Position, amount: number): Position {
  const clamped = Math.min(1, Math.max(0, amount))
  return { x: from.x + (to.x - from.x) * clamped, y: from.y + (to.y - from.y) * clamped }
}
```

- [ ] **Step 4: Run the tests to verify they pass**

Run:

```powershell
node --test tests/petMotion.test.ts
```

Expected: 4 tests pass.

### Task 3: Implement Pure Meeting Eligibility

**Files:**
- Modify: `tests/petMotion.test.ts`
- Create: `src/components/desktop/petInteraction.ts`

- [ ] **Step 1: Write the failing interaction tests**

Append to `tests/petMotion.test.ts`:

```ts
import { canPetsInteract } from '../src/components/desktop/petInteraction.ts'

const snapshot = (petId: string, x: number, phase: 'resting' | 'patrolling' | 'dragged' | 'returning' | 'interacting' = 'patrolling') => ({
  petId, position: { x, y: 290 }, edge: 'bottom' as const, rotation: 0, distance: x - 10, phase,
})

test('allows nearby edge pets to interact outside cooldown', () => {
  assert.equal(canPetsInteract(snapshot('a', 100), snapshot('b', 170), 1000, 500), true)
})

test('blocks meetings during cooldown and drag recovery', () => {
  assert.equal(canPetsInteract(snapshot('a', 100), snapshot('b', 170), 400, 500), false)
  assert.equal(canPetsInteract(snapshot('a', 100, 'dragged'), snapshot('b', 170), 1000, 500), false)
  assert.equal(canPetsInteract(snapshot('a', 100, 'returning'), snapshot('b', 170), 1000, 500), false)
})
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
node --test tests/petMotion.test.ts
```

Expected: FAIL with module-not-found for `petInteraction.ts`.

- [ ] **Step 3: Implement the meeting rule**

Create `src/components/desktop/petInteraction.ts`:

```ts
import { PetMotionSnapshot } from './petMotion'

const ELIGIBLE_PHASES = new Set(['resting', 'patrolling'])

export function canPetsInteract(
  left: PetMotionSnapshot,
  right: PetMotionSnapshot,
  now: number,
  cooldownUntil: number,
  threshold = 110,
) {
  if (now < cooldownUntil) return false
  if (!ELIGIBLE_PHASES.has(left.phase) || !ELIGIBLE_PHASES.has(right.phase)) return false
  if (left.edge !== right.edge) return false
  return Math.hypot(left.position.x - right.position.x, left.position.y - right.position.y) <= threshold
}
```

- [ ] **Step 4: Run tests to verify they pass**

Run:

```powershell
node --test tests/petMotion.test.ts
```

Expected: 6 tests pass.

### Task 4: Integrate Patrol, Drag, Return, And Meetings

**Files:**
- Modify: `tests/test_frontend_line_dogs.py`
- Modify: `src/components/desktop/PetSprite.tsx`
- Modify: `src/components/desktop/DesktopCanvas.tsx`

- [ ] **Step 1: Write the failing frontend integration regression test**

Add this method to `FrontendLineDogRegressionTests`:

```python
    def test_desktop_pets_wire_patrol_drag_return_and_interaction(self):
        sprite = (
            ROOT / "src" / "components" / "desktop" / "PetSprite.tsx"
        ).read_text(encoding="utf-8")
        canvas = (
            ROOT / "src" / "components" / "desktop" / "DesktopCanvas.tsx"
        ).read_text(encoding="utf-8")

        self.assertIn("phase === 'dragged' ? 'drag'", sprite)
        self.assertIn("phase === 'interacting' ? 'interact'", sprite)
        self.assertIn("nearestPerimeterPoint", sprite)
        self.assertIn("requestAnimationFrame", sprite)
        self.assertIn("canPetsInteract", canvas)
        self.assertIn("interactionToken", canvas)
```

- [ ] **Step 2: Run the Python test to verify it fails**

Run:

```powershell
python -m unittest tests/test_frontend_line_dogs.py -v
```

Expected: FAIL because the patrol integration is not wired yet.

- [ ] **Step 3: Extend `PetSpriteProps` and import motion helpers**

In `src/components/desktop/PetSprite.tsx`, import:

```ts
import {
  advanceDistance,
  clampPosition,
  DEFAULT_MOTION_OPTIONS,
  lerpPosition,
  nearestPerimeterPoint,
  perimeterLength,
  PetMotionSnapshot,
  placementAtDistance,
} from './petMotion'
```

Extend the props:

```ts
interface PetSpriteProps {
  pet: PetState
  position: { x: number; y: number }
  onClick: () => void
  interactionToken: string | null
  onMotionUpdate: (snapshot: PetMotionSnapshot) => void
}
```

- [ ] **Step 4: Add the local state machine**

Inside `PetSprite`, add local refs and state for:

```ts
const PATROL_SPEED = 52
const RETURN_SPEED = 240
const RELEASE_PAUSE_MS = 650

const [phase, setPhase] = useState<PetMotionSnapshot['phase']>('resting')
const [rotation, setRotation] = useState(0)
const perimeterDistanceRef = useRef(0)
const directionRef = useRef<1 | -1>(Math.random() > 0.5 ? 1 : -1)
const returnStartedAtRef = useRef<number | null>(null)
const returnFromRef = useRef(currentPos)
const returnTargetRef = useRef(nearestPerimeterPoint(currentPos, {
  width: window.innerWidth,
  height: window.innerHeight,
}))
const draggedRef = useRef(false)
const lastFrameRef = useRef<number | null>(null)
```

Add an effect that initializes the closest perimeter distance from the supplied
position and emits snapshots through `onMotionUpdate`.

Add one `requestAnimationFrame` effect:

- while `patrolling`, advance perimeter distance by `PATROL_SPEED * dt`;
- while `returning`, interpolate from release point to nearest edge using
  `RETURN_SPEED`;
- while `resting`, resume patrol after a randomized `900-2400ms` timeout;
- while `dragged` or `interacting`, do not advance coordinates;
- update `rotation` from `placementAtDistance`;
- emit `PetMotionSnapshot` after coordinate changes;
- cancel the animation frame and timers in cleanup.

- [ ] **Step 5: Update drag behavior**

Change pointer-down behavior to:

```ts
draggedRef.current = false
setPhase('dragged')
```

During mouse movement:

```ts
draggedRef.current = true
setCurrentPos(clampPosition({
  x: e.clientX - dragOffset.x,
  y: e.clientY - dragOffset.y,
}, { width: window.innerWidth, height: window.innerHeight }))
setRotation(0)
```

On release:

```ts
setIsDragging(false)
const target = nearestPerimeterPoint(currentPos, {
  width: window.innerWidth,
  height: window.innerHeight,
})
returnFromRef.current = currentPos
returnTargetRef.current = target
returnStartedAtRef.current = performance.now() + RELEASE_PAUSE_MS
setPhase('returning')
window.electronAPI?.setIgnoreMouseEvents(true)
```

Only invoke the existing click callback when `draggedRef.current` is false.

- [ ] **Step 6: Add interaction and orientation rendering**

Synchronize `interactionToken` into phase:

```ts
useEffect(() => {
  if (isDragging) return
  setPhase(interactionToken ? 'interacting' : 'resting')
}, [interactionToken, isDragging])
```

Choose visual state before rendering:

```ts
if (phase === 'dragged') visualState = 'drag'
else if (phase === 'interacting') visualState = 'interact'
else if (phase === 'patrolling' || phase === 'returning') visualState = 'patrol'
```

Wrap the existing avatar:

```tsx
<div className="pet-avatar-orientation" style={{ transform: `rotate(${rotation}deg)` }}>
  <div className="pet-avatar" style={{ filter: `drop-shadow(0 0 10px ${glowColor})` }}>
    <LineDogAvatar petId={pet.petId} visualState={visualState} />
  </div>
</div>
```

Add CSS:

```css
.pet-avatar-orientation {
  transition: transform 0.25s ease;
  transform-origin: center;
}
```

- [ ] **Step 7: Coordinate meetings in `DesktopCanvas`**

Import React hooks, `canPetsInteract`, and `PetMotionSnapshot`. Add:

```ts
const INTERACTION_MS = 3200
const INTERACTION_COOLDOWN_MS = 9000
const snapshotsRef = useRef<Record<string, PetMotionSnapshot>>({})
const interactionTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)
const cooldownUntilRef = useRef(0)
const [interactionToken, setInteractionToken] = useState<string | null>(null)

const handleMotionUpdate = useCallback((snapshot: PetMotionSnapshot) => {
  snapshotsRef.current[snapshot.petId] = snapshot
  if (snapshot.phase === 'dragged' && interactionToken) {
    setInteractionToken(null)
    return
  }
  if (interactionToken || pets.length !== 2) return
  const [left, right] = pets.map((pet) => snapshotsRef.current[pet.petId])
  if (!left || !right || !canPetsInteract(left, right, Date.now(), cooldownUntilRef.current)) return
  setInteractionToken(crypto.randomUUID())
  cooldownUntilRef.current = Date.now() + INTERACTION_COOLDOWN_MS
  interactionTimeoutRef.current = setTimeout(() => setInteractionToken(null), INTERACTION_MS)
}, [interactionToken, pets])
```

Clean up `interactionTimeoutRef` on unmount. Pass both new props to each
`PetSprite`:

```tsx
interactionToken={interactionToken}
onMotionUpdate={handleMotionUpdate}
```

- [ ] **Step 8: Run integration checks**

Run:

```powershell
python -m unittest tests/test_frontend_line_dogs.py -v
node --test tests/petMotion.test.ts
npx tsc --noEmit
```

Expected: Python regression tests, 6 Node tests, and TypeScript checking pass.

### Task 5: Build And Perform Visual Smoke Test

**Files:**
- Verify: `src/components/desktop/petMotion.ts`
- Verify: `src/components/desktop/petInteraction.ts`
- Verify: `src/components/desktop/PetSprite.tsx`
- Verify: `src/components/desktop/DesktopCanvas.tsx`
- Verify: `src/components/desktop/LineDogAvatar.tsx`
- Verify: `public/line-dogs/`

- [ ] **Step 1: Run all automated checks**

Run:

```powershell
python -m unittest discover -s tests -v
node --test tests/petMotion.test.ts
npx tsc --noEmit
npx vite build
```

Expected: all Python and Node tests pass, TypeScript passes, and Vite writes the
production frontend and Electron bundles.

- [ ] **Step 2: Start an isolated local preview**

Run:

```powershell
npm run preview -- --host 127.0.0.1 --port 4173
```

Expected: preview server starts successfully without taking over the user's
existing backend process.

- [ ] **Step 3: Verify the rendered behavior**

Check:

1. Both dogs move along the bottom edge and eventually traverse side and top
   edges.
2. The image rotates at corners and remains fully visible.
3. Dragging pauses patrol and shows the drag GIF.
4. Releasing inside the screen pauses briefly, returns to the nearest edge, and
   resumes patrol.
5. When the pets meet on an edge, both pause and show the shared interaction GIF
   once, then resume without immediately retriggering.
6. Clicking without dragging still opens chat.

- [ ] **Step 4: Stop only the isolated preview process**

Stop the foreground preview with `Ctrl+C`. Do not stop the user's existing
backend process or unrelated Electron windows.

