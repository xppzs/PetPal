# Remove Audio Features And Default Topmost Plan

## Task 1: Lock The Regression Contract

- add source-level tests for removed backend TTS files and endpoints
- add source-level tests for removed frontend STT files, settings, and voice data
- migrate WebSocket tests to `pet_reply`
- assert Electron window and tray defaults are topmost
- run the focused suite and confirm RED

## Task 2: Remove Frontend Audio Surface

- remove STT button and recognition manager
- remove the settings voice tab and voice store values
- remove per-pet voice metadata
- replace speech state names with reply names
- remove the `speak` avatar state and line-dog GIF assets
- update text preview helper terminology

## Task 3: Remove Backend Audio Surface

- remove TTS startup and HTTP routes
- remove the `edge-tts` dependency and environment settings
- remove per-pet voice models and JSON configuration
- delete each backend TTS implementation file explicitly
- emit `pet_reply` for textual replies

## Task 4: Default To Topmost

- set BrowserWindow `alwaysOnTop` to `true`
- set the tray check item default to checked
- retain the existing manual tray toggle

## Task 5: Verify And Review

- clean active documentation and sprite generation tooling
- run focused tests after each implementation slice
- run the full Python and Node suites
- run TypeScript compilation, Vite build, diff checks, and tracked-source search
- review the final diff and commit the completed bug fixes
