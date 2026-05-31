# Remove Audio Features And Default Topmost Design

## Scope

PetPal keeps text chat and short-lived text reply bubbles. It removes the
unreliable audio feature set completely:

- remove backend TTS providers and HTTP endpoints
- remove frontend STT controls and browser recognition helpers
- remove voice settings and per-pet voice configuration
- remove the line-dog `speak` GIF state and its assets
- rename the text-only WebSocket event from `pet_speak` to `pet_reply`
- rename frontend text-bubble state from speech terminology to reply terminology

Conversation orchestration may still use `speaker_id` and `current_speaker` as
ordinary dialogue concepts. Those names do not represent audio synthesis.

## Text Reply Flow

The backend emits `pet_reply` for a pet's textual answer. The frontend validates
that event, stores the reply text temporarily, and renders the existing bubble
for four seconds. Reply bubbles do not force a special avatar GIF or avatar
animation.

## Window Layering

The Electron pet window starts with `alwaysOnTop: true`. The tray item remains a
checkable user override and starts checked. Toggling it continues to call
Electron's floating always-on-top behavior.

## Cleanup Boundary

Tracked source files and active configuration must not retain TTS, STT, voice
configuration, or the old text-event name. Historical planning documents may
describe earlier iterations, but application code, active docs, generated
sprite tooling, tests, and environment templates are migrated.

## Verification

- add source-level regression checks before implementation
- run Python source tests and backend tests
- run all Node tests
- run TypeScript compilation and Vite production build
- use a final tracked-source search to detect audio feature residue
