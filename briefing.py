"""Claude writes a spoken-style morning market prep briefing from the
day's econ calendar, overnight gaps, and current open positions -- a
single call, no tool use, since the data is already assembled by the
time Claude sees it. Same claude-opus-5 + exception-handling shape as
Project #41's analyst.py.
"""
from __future__ import annotations

import anthropic

from econ_calendar import EconEvent
from overnight_gaps import GapReport
from risk_exposure import Position

MODEL = "claude-opus-5"

client = anthropic.Anthropic()

SYSTEM_PROMPT = (
    "You write a short pre-market briefing meant to be read aloud, not read on a "
    "screen -- no markdown, no bullet points, no headers, just natural spoken "
    "sentences a trader could listen to while making coffee. Cover, in order: "
    "today's high-impact econ events and when they land, which watchlist tickers "
    "gapped overnight and by how much, and the current open position exposure "
    "and unrealized P&L. Keep it to 30-45 seconds of spoken material -- concise, "
    "not a data dump."
)


def _build_prompt(events: list[EconEvent], gaps: list[GapReport], positions: list[Position]) -> str:
    lines = ["Today's econ calendar:"]
    for e in events:
        lines.append(f"  {e.time_et} ET -- {e.name} ({e.impact} impact)")

    lines.append("\nOvernight gaps:")
    for g in gaps:
        lines.append(
            f"  {g.ticker}: {g.gap_pct:+.2f}% (prior close ${g.prior_close:.2f} -> "
            f"premarket ${g.premarket_price:.2f})"
        )

    lines.append("\nCurrent open positions:")
    if not positions:
        lines.append("  (flat -- no open positions)")
    for p in positions:
        lines.append(
            f"  {p.ticker}: {p.qty:+.0f} shares, ${p.market_value:,.2f} market value, "
            f"${p.unrealized_pnl:+,.2f} unrealized P&L"
        )

    lines.append("\nWrite the spoken briefing now.")
    return "\n".join(lines)


def generate_briefing(events: list[EconEvent], gaps: list[GapReport], positions: list[Position]) -> dict:
    """Returns {"text": str | None, "reason": str | None}."""
    prompt = _build_prompt(events, gaps, positions)

    try:
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "medium"},
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.RateLimitError as e:
        return {"text": None, "reason": f"rate_limited: {e}"}
    except anthropic.APIStatusError as e:
        return {"text": None, "reason": f"api_error({e.status_code}): {e.message}"}
    except anthropic.APIConnectionError as e:
        return {"text": None, "reason": f"connection_error: {e}"}

    if response.stop_reason == "refusal":
        return {"text": None, "reason": "refused"}

    text = next((b.text for b in response.content if b.type == "text"), None)
    if text is None:
        return {"text": None, "reason": "no_text_in_response"}
    return {"text": text, "reason": None}
