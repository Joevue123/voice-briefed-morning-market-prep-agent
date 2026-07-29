#!/usr/bin/env python3
"""CLI entrypoint: assembles today's econ calendar, overnight gaps, and
open positions, asks Claude for a spoken-style briefing, and synthesizes
it to an MP3.

    python morning_prep.py [--out briefing.mp3]

Data sources are synthetic by default -- see the README's "Not in scope"
note on wiring to Project #04's econ feed, real pre-market quotes, and a
live account.
"""
from __future__ import annotations

import argparse

from dotenv import load_dotenv

load_dotenv()

from briefing import generate_briefing
from econ_calendar import get_todays_events
from overnight_gaps import synthetic_gaps
from risk_exposure import synthetic_positions
from tts import synthesize


def run(out_path: str) -> dict:
    events = get_todays_events()
    gaps = synthetic_gaps()
    positions = synthetic_positions()

    result = generate_briefing(events, gaps, positions)
    if result["text"] is None:
        return result

    synthesize(result["text"], out_path)
    return {**result, "audio_path": out_path}


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--out", default="briefing.mp3")
    args = parser.parse_args()

    result = run(args.out)

    if result["text"] is None:
        print(f"Could not generate a briefing: {result['reason']}")
        return

    print("=== Morning Briefing ===\n")
    print(result["text"])
    print(f"\nAudio saved to {result['audio_path']}")


if __name__ == "__main__":
    main()
