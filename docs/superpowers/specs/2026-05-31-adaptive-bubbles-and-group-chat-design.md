# Adaptive Desktop Bubbles And Group Chat Design

## Goal

Improve the desktop conversation experience without adding permanent visual clutter:

- make the short-lived speech bubble above each dog adapt naturally to its text;
- add one shared group chat for the user, Tuanzai, and Maimai while preserving private chats;
- let the user tune how often the dogs chat with each other.

## Desktop Reply Bubble

The desktop reply bubble remains a short-lived preview rather than an interactive control.
It appears for four seconds after a visible pet reply and then disappears.

The bubble uses content-aware sizing:

- width grows with the message until it reaches a readable maximum;
- short messages keep a compact minimum width;
- text wraps naturally instead of collapsing into a narrow vertical strip;
- the bubble stays visually anchored above the speaking dog;
- previews continue to pass through `createSafeReplyPreview`, which hides multiline
  content and sensitive-looking values and truncates long content.

The full message remains available in the chat panel even when the desktop preview
is hidden or truncated.

## Unified Chat Panel

PetPal uses one chat panel with three tabs:

- `群聊`
- `团子`
- `麦麦`

Clicking a dog opens the panel on that dog's private tab. The toolbar chat button
opens the group tab. Private chat behavior remains unchanged.

The group tab contains messages from the user and both dogs. Each pet message
shows its speaker. User messages align consistently with existing private chat.

Automatic pet conversations do not force the group panel open. Instead:

- the speaking dog shows a short-lived desktop bubble;
- the group-chat toolbar entry shows an unread count;
- opening the group tab clears the unread count.

## Natural Group Conversation

When the user sends a message in group chat:

1. the backend stores the user's message;
2. one available dog is chosen as the first responder;
3. after a small randomized delay, that dog replies using recent group context;
4. the second dog may naturally join after another randomized delay;
5. the backend broadcasts each message as a group-chat event and stores it.

The second response is probabilistic. The decision considers whether the other dog
is available and uses a configurable probability with room for future personality
weighting. This avoids a rigid pattern where every user message always creates two
pet replies.

Existing autonomous pet-to-pet conversations also write their turns into the same
group chat. The existing relationship updates and desktop interaction behavior
remain intact.

## Persistence And Memory

SQLite is the source of truth for group messages. It stores:

- message ID;
- sender kind (`user` or `pet`);
- sender ID when the sender is a pet;
- text;
- optional emotion;
- source (`user_group` or `pet_auto`);
- creation timestamp.

The frontend requests and displays the most recent 200 messages when the WebSocket
session connects. The SQLite history remains durable across restarts.

Group chat is also submitted to the existing long-term memory system. Each pet can
reuse shared context in future group responses. The renderer keeps only a bounded
recent history for responsive UI rendering.

## Automatic Conversation Frequency

The settings panel includes an automatic pet-chat frequency control:

- range: `0-8` approximate conversations per hour;
- default: `2.5`;
- `0`: disable automatic pet conversations;
- display the selected value in plain language.

The backend owns the setting because it owns scheduling. The selected value is
persisted in SQLite and exposed through a small settings API.

The orchestrator schedules the next conversation with a randomized interval derived
from the selected rate. It does not use a fixed timer cadence. When the dogs are
busy, unavailable, or already talking, that attempt is skipped and the next
randomized interval is scheduled.

Manual pet-conversation triggers remain available regardless of the automatic rate.

## Protocol

Client-to-server WebSocket messages gain:

- `group_user_message` with `text`;

Server-to-client WebSocket messages gain:

- `group_chat_history` with bounded recent messages;
- `group_chat_message` with one persisted message.

Frequency uses HTTP endpoints:

- `GET /api/settings/pet-chat-frequency`
- `PUT /api/settings/pet-chat-frequency`

The backend validates the range and returns a clear `422` response for invalid
values. WebSocket payload validation continues to reject unsupported message types
and malformed messages.

## Error Handling

- Group messages with blank text are rejected.
- Group messages are trimmed before storage and model use.
- Failed LLM calls still return the client's existing fallback response and do not
  break the WebSocket session.
- A failed optional second response does not discard the first response.
- Missing group history is treated as an empty conversation.
- Invalid frequency values never alter the persisted setting.
- Automatic scheduling cannot overlap an active conversation.

## Testing

Implementation follows red-green-refactor cycles.

Frontend tests cover:

- desktop bubble style rules that allow readable wrapping and bounded width;
- chat-store bounded group history and unread behavior;
- WebSocket protocol validation for group history and group messages;
- automatic conversation frequency helper formatting if extracted.

Backend tests cover:

- SQLite group-message persistence and bounded reads;
- default, valid, and invalid frequency settings;
- randomized interval bounds and disabled scheduling;
- group-user-message validation;
- first response plus optional second response broadcasts;
- automatic pet turns persisted into the group transcript.

Final verification runs:

```powershell
npx tsc --noEmit
node --experimental-strip-types --test tests/*.test.ts
python -m pytest
npm run build
```

After verification, run a CodeRabbit review over the uncommitted implementation
diff and address actionable issues.
