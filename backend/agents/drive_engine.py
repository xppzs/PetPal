"""Lightweight drive metabolism inspired by OpenHer's time-aware drives."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from typing import Optional


DRIVE_IDS = ("connection", "novelty", "expression", "safety", "play")


@dataclass(frozen=True)
class DriveImpulse:
    drive_id: str
    tension: float


class DriveEngine:
    """Tracks slowly changing internal needs without requiring an LLM call."""

    def __init__(self, baseline: Optional[dict] = None, clock: Optional[float] = None):
        self.baseline = {drive_id: 0.5 for drive_id in DRIVE_IDS}
        if baseline:
            self.baseline.update(baseline)
        self.tension = {drive_id: 0.0 for drive_id in DRIVE_IDS}
        self.last_tick = time.time() if clock is None else clock

    @classmethod
    def from_traits(cls, traits):
        return cls(baseline={
            "connection": 0.3 + traits.extraversion * 0.5,
            "novelty": 0.3 + traits.openness * 0.4,
            "expression": 0.25 + traits.extraversion * 0.35,
            "safety": 0.25 + traits.neuroticism * 0.4,
            "play": 0.25 + traits.extraversion * 0.45,
        })

    def tick(self, now: Optional[float] = None) -> float:
        now = time.time() if now is None else now
        delta_hours = max(0.0, (now - self.last_tick) / 3600.0)
        self.last_tick = now
        if delta_hours <= 0:
            return 0.0

        decay = math.exp(-0.08 * delta_hours)
        for drive_id in DRIVE_IDS:
            self.tension[drive_id] *= decay

        self.tension["connection"] += 0.15 * delta_hours
        self.tension["novelty"] += 0.05 * delta_hours
        self.tension["expression"] += 0.02 * delta_hours
        self._clamp()
        return delta_hours

    def apply_user_interaction(self):
        self.relieve("connection", 0.45)
        self.relieve("novelty", 0.25)
        self.relieve("expression", 0.2)

    def apply_action(self, action: str):
        if action == "pet":
            self.relieve("connection", 0.35)
            self.relieve("safety", 0.15)
        elif action == "play":
            self.relieve("play", 0.5)
            self.relieve("novelty", 0.3)
        elif action == "feed":
            self.relieve("safety", 0.2)

    def relieve(self, drive_id: str, amount: float):
        if drive_id in self.tension:
            self.tension[drive_id] = max(0.0, self.tension[drive_id] - amount)

    def strongest_impulse(self, threshold: float = 0.8) -> Optional[DriveImpulse]:
        drive_id = max(DRIVE_IDS, key=lambda key: self.tension[key])
        tension = self.tension[drive_id]
        if tension < threshold:
            return None
        return DriveImpulse(drive_id=drive_id, tension=tension)

    def get_prompt_context(self) -> str:
        impulse = self.strongest_impulse(threshold=0.55)
        if not impulse:
            return "内在需求平稳"
        labels = {
            "connection": "想和主人亲近",
            "novelty": "有点无聊，想看看新鲜事",
            "expression": "有话想说",
            "safety": "希望得到安稳感",
            "play": "想玩一会儿",
        }
        return f"内在需求：{labels[impulse.drive_id]}"

    def snapshot(self) -> dict:
        return {
            "baseline": dict(self.baseline),
            "tension": dict(self.tension),
        }

    def _clamp(self):
        for drive_id in DRIVE_IDS:
            self.tension[drive_id] = min(1.5, max(0.0, self.tension[drive_id]))
