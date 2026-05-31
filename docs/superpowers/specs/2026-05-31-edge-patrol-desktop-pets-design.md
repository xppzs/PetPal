# Edge Patrol Desktop Pets Design

## Goal

Make the two existing line-dog pets behave like basic desktop pets: they patrol
around the screen edges, remain draggable, play a dedicated drag animation,
return to the nearest edge after being released, and briefly interact when they
meet.

## Scope

This phase changes frontend movement and animation selection only. It does not
change pet personalities, chat behavior, backend agents, WebSocket messages, or
the existing line-dog identity.

## Interaction Model

Each pet moves through a small local state machine:

- `resting`: pause at the current edge position for a randomized short delay.
- `patrolling`: move clockwise or counterclockwise along the rectangular screen
  perimeter.
- `dragged`: stop automatic movement and follow the pointer while showing a
  dedicated drag GIF.
- `returning`: after release, pause briefly and move in a straight line to the
  nearest screen edge.
- `interacting`: when both pets are near one another on an edge, pause patrol
  and show an interaction GIF for a short duration.

After `returning`, the pet resumes `resting` at its nearest edge. After
`interacting`, both pets resume patrol independently.

## Edge Geometry

Treat the visible browser viewport as a rectangle with padding so pets remain
fully visible:

- bottom edge: normal upright orientation;
- right edge: rotate counterclockwise by 90 degrees;
- top edge: rotate 180 degrees;
- left edge: rotate clockwise by 90 degrees.

Movement is modeled by one perimeter distance rather than separate `x` and `y`
rules. A pure helper converts perimeter distance into `{ position, edge,
rotation }`. This keeps corners continuous and makes the behavior independently
testable.

When the viewport changes size, clamp each pet to the updated perimeter.

## Drag Behavior

Dragging always overrides automatic behavior:

1. Pointer down changes the state to `dragged`.
2. Pointer movement updates the local position while clamping the pet inside
   the visible viewport.
3. The avatar uses a drag GIF while held.
4. Pointer up keeps the pet at the release point for a short delay.
5. The pet enters `returning`, travels to the nearest screen edge, and resumes
   patrol from that edge.

The pet remains clickable when it was not actually dragged. Existing chat-open
behavior remains unchanged.

## Pet Interaction

Each pet reports its current position and movement phase to `DesktopCanvas`.
When the two pets are both on an edge, neither is being dragged, neither is
returning, and their distance is below a small threshold, `DesktopCanvas`
assigns a shared interaction token for several seconds.

During the token lifetime:

- automatic movement pauses for both pets;
- both sprites display the same two-dog interaction GIF;
- the interaction has a cooldown so the dogs do not immediately repeat it.

Dragging either pet cancels the interaction for that pet immediately.

## Components

### `src/components/desktop/petMotion.ts`

Pure geometry helpers:

- calculate perimeter length;
- convert perimeter distance to edge position and rotation;
- find the nearest edge point after dragging;
- advance movement while preserving direction;
- clamp pointer-driven positions to the viewport.

### `src/components/desktop/PetSprite.tsx`

Owns one pet's local movement state, timers, drag behavior, orientation, and
animation state. It exposes motion updates to the parent and accepts an optional
interaction token.

### `src/components/desktop/DesktopCanvas.tsx`

Coordinates the two pets. It stores their latest motion snapshots, detects
eligible meetings, applies a shared interaction token, and enforces cooldown.

### `src/components/desktop/LineDogAvatar.tsx`

Adds `drag` and `interact` visual states and maps them to downloaded local GIF
assets.

### `public/line-dogs/`

Adds the smallest required local asset set:

- one drag GIF;
- one two-dog interaction GIF.

The existing attribution file records their upstream source and personal-use
restriction. Existing idle and emotion GIFs remain unchanged.

## Error Handling

- Missing viewport dimensions fall back to the current browser dimensions.
- Invalid or negative perimeter distances normalize into the valid range.
- Drag coordinates are clamped before rendering.
- If an optional interaction asset fails to load, normal patrol resumes after
  the interaction timer; movement state does not depend on image loading.

## Testing

Add source-level regression coverage for the local GIF mappings and pure unit
tests for:

- all four edge orientations;
- continuous movement through corners;
- negative and oversized perimeter distances;
- nearest-edge selection after dragging;
- viewport clamping;
- interaction eligibility and cooldown conditions.

Run TypeScript checking, Vite production build, Python regression tests, and a
local browser preview smoke test after implementation.

## Deferred Work

The following are intentionally outside this phase:

- AI-selected movement plans from the Python backend;
- physics, jumping, gravity, or collision with desktop icons;
- persisted positions across application restarts;
- more than two pets interacting simultaneously;
- additional generated art unless the selected GIF assets prove unsuitable in
  the rendered application.
