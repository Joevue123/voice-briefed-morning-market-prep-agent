"""Today's high-impact econ calendar events -- a small static/synthetic
list standing in for Project #04's real econ-news-feed pull. This
project's tech list has no PostgreSQL, so it doesn't wire into #04's
live feed; see the README's "Not in scope" note.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EconEvent:
    time_et: str
    name: str
    impact: str  # "high", "medium", "low"


def get_todays_events() -> list[EconEvent]:
    return [
        EconEvent("08:30", "CPI (Core, YoY)", "high"),
        EconEvent("10:00", "ISM Manufacturing PMI", "medium"),
        EconEvent("14:00", "FOMC Meeting Minutes", "high"),
    ]
