"""Local-first foresight extraction for explicit user plans."""

from __future__ import annotations

from typing import Optional


FUTURE_MARKERS = ("明天", "后天", "今晚", "周末", "下周", "下个月", "待会", "稍后")
PLAN_MARKERS = ("要去", "准备", "打算", "计划", "预约", "记得", "需要")


def extract_foresight_candidate(text: str) -> Optional[dict]:
    normalized = text.strip()
    if not normalized:
        return None
    if not any(marker in normalized for marker in FUTURE_MARKERS):
        return None
    if not any(marker in normalized for marker in PLAN_MARKERS):
        return None

    return {
        "prediction": f"主人提到未来计划：{normalized}",
        "confidence": 0.72,
        "time_range": next(
            marker for marker in FUTURE_MARKERS if marker in normalized
        ),
        "category": "user_plan",
    }
