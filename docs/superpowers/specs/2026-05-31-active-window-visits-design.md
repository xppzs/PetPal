# Active Window Visits Design

Date: 2026-05-31

## Goal

Let a resting line dog occasionally visit the bottom edge of the user's active
window without collecting sensitive desktop information or disrupting normal
screen-edge patrol.

## Privacy Boundary

PetPal may read only the active window rectangle:

```text
{ x, y, width, height }
```

It must not read, transmit, log, or persist:

- window title
- process name
- document name
- URL
- page text
- window history

The Windows probe may inspect the foreground window PID internally only to reject
PetPal's own process. The PID must not cross the Electron IPC boundary.

## Behavior

Normal patrol remains unchanged: dogs walk only along the screen bottom and side
edges. While resting, each dog may independently attempt a low-frequency visit.
If a valid external active-window rectangle exists, the dog moves to a clamped
point near that window's bottom edge, pauses for a short visit, and then returns
to the nearest normal screen perimeter point.

The feature is ambient and intentionally subtle:

- probe no more than once every 15 seconds per dog
- attempt a visit with a 25% probability
- remain near the window for 2-5 seconds
- skip visits during drag, pet-to-pet interaction, or another movement phase

## Architecture

`electron/activeWindow.ts` owns the Windows probe and rectangle sanitization.
`electron/ipc.ts` exposes one read-only `desktop:getActiveWindowBounds` handler.
`electron/preload.ts` exposes a typed renderer bridge.

`src/components/desktop/windowVisit.ts` contains pure visit timing and target
calculation helpers. `PetSprite.tsx` adds `visiting_window` to its existing motion
state machine and invokes the bridge only from the resting phase.

## Error Handling

The probe returns `null` on non-Windows systems, PowerShell errors, missing
foreground windows, PetPal's own foreground window, invisible windows, minimized
windows, and invalid rectangles. Renderer-side failures also degrade to `null`.
Normal patrol must continue unchanged.

## Testing

- Node tests for rectangle sanitization and visit target clamping.
- Node tests for probability and visit duration helpers.
- Python source-level regression checks for privacy-sensitive strings and bridge
  wiring.
- TypeScript compilation, production build, and complete existing suites.

## Deferred

Window-top walking, title-aware behavior, per-application personalities, and
window-history analytics are explicitly excluded.
