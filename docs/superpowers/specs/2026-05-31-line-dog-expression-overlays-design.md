# Line Dog Expression Overlays Design

Date: 2026-05-31

## Goal

Make each line dog's existing emotional state visible through small ambient
symbols while preserving the current GIF identity and uncluttered desktop.

## Scope

PetPal adds expression overlays for five primary emotions already emitted by the
backend:

| Emotion | Overlay |
| --- | --- |
| `excited` | Two small sparkling stars |
| `sleepy` | A floating `Zzz` trail |
| `anxious` | A small sweat drop |
| `angry` | A compact anger mark |
| `bored` | A subtle ellipsis |

Existing GIF behavior remains unchanged for `happy`, `sad`, `think`, replies,
patrol, climbing, drag, and pet-to-pet interaction states.

## Visual Rules

Overlays are decorative, pointer-transparent, and positioned near the avatar
rather than above the pet as a persistent label. Only one overlay may appear at
a time. Symbols use small inline SVG shapes or short text where that better
matches the symbol (`Zzz` and ellipsis). CSS provides gentle animation and
honors reduced-motion preferences.

Motion-specific gestures take priority over mood decoration. The overlay is
hidden while a pet is dragged or participating in a pet-to-pet interaction.
During ordinary rest, patrol, climbing, window visits, replies, and thinking it
may remain visible because it acts as a low-key mood accent.

## Architecture

`src/components/desktop/petExpression.ts` owns a pure
`getPetExpressionOverlay(primaryEmotion, motionPhase)` mapping. It returns a
small closed union or `null`, keeping emotion policy out of the rendering
component.

`src/components/desktop/PetExpressionOverlay.tsx` renders the mapped overlay with
accessible decorative semantics (`aria-hidden`) and stable CSS class names.
`PetSprite.tsx` asks for the overlay and renders it alongside the avatar.

`src/styles/global.css` owns positioning, colors, animations, and the
`prefers-reduced-motion` override.

## Privacy and Interaction

The overlay uses only the already-local `primaryEmotion` string received from
the PetPal backend. It adds no desktop sensing, network calls, storage, or
interaction handlers. `pointer-events: none` prevents it from affecting drag,
click, and window click-through behavior.

## Error Handling

Unknown, empty, and unsupported emotion labels map to `null`. This keeps the
renderer resilient if the backend adds a new emotion before the frontend gains
a corresponding visual treatment.

## Testing

- Node tests verify all five emotion mappings, unsupported labels, and
  drag/interaction suppression.
- Python source-level checks verify the renderer wiring, decorative semantics,
  pointer transparency, and reduced-motion CSS.
- Full Python, pytest, Node, TypeScript, Vite build, and diff checks run before
  completion.

## Deferred

New AI-generated GIF assets, configurable overlay themes, persistent expression
history, sound effects, and expression-specific click actions are excluded.
