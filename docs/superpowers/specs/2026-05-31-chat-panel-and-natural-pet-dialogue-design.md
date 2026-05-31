# Chat Panel And Natural Pet Dialogue Design

## Goal

Improve the visible conversation experience while making the two line dogs
naturally talk to each other after an on-screen meeting. Keep the desktop calm:
the dogs remain the only persistent elements, and conversations appear only
when relevant.

## Approaches Considered

### Recommended: Connect Physical Meetings To The Existing Orchestrator

When the two rendered dogs meet, the frontend starts the existing shared
interaction animation and sends the existing `trigger_pet_convo` WebSocket
message. The backend orchestrator remains the single owner of dialogue
generation, turn order, relationship updates, and concurrency control.

This is the smallest reliable design because PetPal already supports manual and
periodic pet conversations. It adds one missing event connection without
duplicating dialogue logic.

### Alternative: Depend Only On The Backend Timer

Leave the visual meeting animation disconnected and rely on the existing
periodic backend loop. This keeps the implementation smaller, but the dogs can
visibly meet without talking and can talk while far apart. The behavior feels
arbitrary, so this option is rejected.

### Alternative: Script Dialogue In The Renderer

Generate canned replies locally whenever dogs meet. This responds immediately
but creates a second conversation engine without personality, memory, or
relationship updates. This option is rejected.

## Natural Meeting Flow

`DesktopCanvas` already detects when exactly two eligible pets become close on
the same screen edge. Extend that moment with an `onPetsMeet` callback.

The callback fires once when a visual interaction starts. A separate
60-second conversation-request cooldown prevents repeated backend requests
while preserving the existing shorter visual interaction cooldown. `App`
handles the callback by sending `{ type: 'trigger_pet_convo' }` through the
existing queued WebSocket hook.

The backend already ignores requests while a conversation is active and already
emits `pet_conversation_start`, `pet_conversation_turn`, and
`pet_conversation_end`. Each emitted turn continues to show a four-second
desktop reply bubble above the speaking dog.

The existing periodic autonomous dialogue loop and toolbar-triggered dialogue
remain available. The new meeting trigger complements them.

## Chat Panel Style

Replace the generic instant-message look with a warm, compact line-dog card:

- warm ivory translucent panel with a soft coral accent
- thin border and subtle layered shadow instead of a heavy generic modal
- real line-dog GIF in the header instead of an emoji stand-in
- Chinese status text and accessible close label
- rounded paper-like bubbles with restrained colors
- pet messages show the speaking dog's name
- pet-to-pet messages additionally show the target dog's name
- user messages use a warm coral fill instead of the current indigo fill
- preserve auto-scroll, text input, close behavior, and mouse passthrough rules

`ChatPanel` receives a `petNames` map from `App`. `ChatBubble` uses that map to
render labels without adding names to the always-visible desktop.

The transient desktop reply bubble receives matching warm styling but stays
text-only so it remains lightweight.

## Error Handling

- WebSocket disconnects continue to use the existing bounded send queue.
- A meeting still completes its visual interaction if the backend is offline.
- The backend remains authoritative: it may skip a request if another
  conversation is active or fewer than two pets are available.
- Missing pet-name entries fall back to a short neutral label.

## Testing

- add unit tests for the conversation-request cooldown helper
- add static frontend regressions for the `onPetsMeet` wiring and queued
  `trigger_pet_convo` send
- add static regressions for the line-dog header avatar, pet-name map, and
  warm reply styles
- run the complete Python and Node suites
- run TypeScript compilation, Vite production build, Python compilation, and
  diff whitespace checks
