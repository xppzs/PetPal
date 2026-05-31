# Persistent Pet Growth Design

Date: 2026-05-31

## Goal

Give each PetPal line dog a local, durable sense of progression without adding
desktop clutter. Growth is visible only when the user opens Settings.

## Scope

Each pet has one SQLite-backed growth profile:

- XP
- derived level
- total rewarded interactions
- per-event counters
- created and last-interaction timestamps

The first version rewards four existing interaction paths:

| Event | XP |
| --- | ---: |
| Pet click | 1 |
| User chat message | 3 |
| Feed | 5 |
| Play | 6 |

The backend owns persistence and level calculation. The frontend only requests
and renders the resulting profile.

## Architecture

`backend/agents/growth.py` contains the pure level calculation and event reward
mapping. `backend/memory/sqlite_store.py` creates the growth table and exposes
read/update methods. `backend/main.py` rewards existing user message and action
flows and exposes `GET /api/agents/growth/{pet_id}`.

The settings panel adds a Growth tab backed by a small React component. It loads
profiles only while the tab is open and reports loading or fetch errors without
affecting the desktop pets.

## Data Model

The SQLite table stores one row per pet. Event counters are stored as JSON so new
rewarded events can be added without a schema migration. Level is derived from XP
on read and after each update, preventing drift between stored XP and displayed
level.

## Error Handling

Unknown pet IDs return HTTP 404. Unknown reward events are rejected in the
growth module instead of silently changing XP. A settings fetch failure renders
an inline error and leaves desktop behavior unchanged.

## Testing

- Unit-test XP thresholds and event rewards.
- Unit-test SQLite persistence and counter increments in an isolated temporary DB.
- Test the HTTP endpoint for valid and unknown pets.
- Add frontend regression checks for the on-demand Growth tab.
- Run Python, Node, TypeScript, production build, and isolated runtime smoke tests.

## Deferred

Achievements, streaks, stat decay, activity-window bonuses, and new expression
assets remain outside this slice. They can build on the same profile later.
