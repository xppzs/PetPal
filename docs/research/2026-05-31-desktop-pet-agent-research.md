# Desktop Pet Agent Research Notes

Date: 2026-05-31

## Sources

- [EverMind-AI/EverOS](https://github.com/EverMind-AI/EverOS)
- [kellyvv/OpenHer](https://github.com/kellyvv/OpenHer)
- [ZYC99/line-dog-desktop-pet](https://github.com/ZYC99/line-dog-desktop-pet)
- [rullerzhou-afk/clawd-on-desk](https://github.com/rullerzhou-afk/clawd-on-desk)
- [alvinunreal/openpets](https://github.com/alvinunreal/openpets)
- [crafter-station/petdex](https://github.com/crafter-station/petdex)
- [R37r0-Gh057/pyCatAI-pet](https://github.com/R37r0-Gh057/pyCatAI-pet)
- [arielingo/Buddy](https://github.com/arielingo/Buddy)

## Adaptations

### EverOS

PetPal already had episode summaries, atomic facts, user profiles, SQLite audit logs,
and a foresight table. The missing link was ingestion. PetPal now captures explicit
future plans from user messages and stores them as foresight records so the existing
memory context can surface them naturally in later replies.

### OpenHer

OpenHer models connection, novelty, expression, safety, and play as time-aware
drives. PetPal now has a smaller local-first drive engine with the same five
dimensions. Connection and novelty tension grow while the user is away, user
interaction relieves tension, and a low-frequency heartbeat can emit a short
proactive message when a drive crosses a threshold.

The full OpenHer genome network, Critic pipeline, KNN style memory, and multimodal
router were intentionally not copied. They add complexity that is not required for
the current desktop-pet milestone.

### line-dog-desktop-pet

The downloaded line-dog GIFs remain the visual source for personal local use. The
upstream repository does not provide a dedicated climbing animation, so PetPal uses
each dog's animated happy state with edge-aware horizontal and vertical transforms.

### clawd-on-desk

Clawd on Desk uses small pet windows and a strong Windows topmost watchdog. PetPal
now defaults to a normal floating overlay and exposes an opt-in tray toggle for
always-on-top mode. Its backend also scans for a free port instead of assuming that
port 8765 belongs to PetPal.

### OpenPets

OpenPets keeps desktop bubbles short and treats them as an ambient surface rather
than a full chat transcript. It also validates bubbles before showing them so
URLs, filesystem paths, secret-like values, code blocks, and multiline text do not
leak onto the desktop. PetPal now applies the same principle to its transient
speech bubbles while retaining the complete reply in the chat panel.

### Petdex, pyCatAI-pet, and Buddy

Petdex keeps animation states organized as a reusable pet package, pyCatAI-pet
explores active-window edge awareness, and Buddy persists companion progression.
PetPal first adopted a dedicated line-dog animation manifest with startup
preloading. It now also has a local SQLite growth profile for each pet: chat,
click, feed, and play interactions award XP while Settings exposes the resulting
level and counters on demand. It now also borrows the active-window-edge idea in
a deliberately smaller form: on Windows, resting pets occasionally visit the
bottom edge of the current external window. PetPal reads rectangle coordinates
only and explicitly excludes titles, process names, URLs, page text, and window
history. The existing emotion model now also drives lightweight expression
overlays: excited sparkles, sleepy `Zzz`, an anxious sweat drop, a compact angry
mark, and a bored ellipsis. Existing GIF assets remain the primary visual
identity.
