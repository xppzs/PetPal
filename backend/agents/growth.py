"""Pure progression rules for durable pet growth profiles."""

from __future__ import annotations


GROWTH_EVENT_XP = {
    "pet": 1,
    "chat": 3,
    "feed": 5,
    "play": 6,
}


def level_for_xp(xp: int) -> int:
    """Return the one-based level for a non-negative XP total."""
    remaining = max(0, xp)
    level = 1

    while remaining >= level * 100:
        remaining -= level * 100
        level += 1

    return level


def reward_for_event(event: str) -> int:
    """Return the configured XP reward or reject an unknown event."""
    try:
        return GROWTH_EVENT_XP[event]
    except KeyError as exc:
        raise ValueError(f"Unsupported growth event: {event}") from exc
