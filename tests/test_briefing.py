from types import SimpleNamespace
from unittest.mock import MagicMock

import anthropic
import httpx
import pytest

import briefing
from econ_calendar import EconEvent
from overnight_gaps import GapReport
from risk_exposure import Position

EVENTS = [EconEvent("08:30", "CPI (Core, YoY)", "high")]
GAPS = [GapReport("SPY", prior_close=421.30, premarket_price=423.85)]
POSITIONS = [Position("SPY", qty=10, market_value=4213.00, unrealized_pnl=85.00)]


def _text_response(text, stop_reason="end_turn"):
    return SimpleNamespace(
        stop_reason=stop_reason,
        content=[SimpleNamespace(type="text", text=text)],
    )


def test_generate_briefing_success(monkeypatch):
    monkeypatch.setattr(
        briefing.client.beta.messages, "create", MagicMock(return_value=_text_response("Good morning."))
    )
    result = briefing.generate_briefing(EVENTS, GAPS, POSITIONS)
    assert result["text"] == "Good morning."
    assert result["reason"] is None


def test_generate_briefing_includes_data_in_prompt(monkeypatch):
    mock_create = MagicMock(return_value=_text_response("Good morning."))
    monkeypatch.setattr(briefing.client.beta.messages, "create", mock_create)

    briefing.generate_briefing(EVENTS, GAPS, POSITIONS)

    prompt = mock_create.call_args.kwargs["messages"][0]["content"]
    assert "CPI (Core, YoY)" in prompt
    assert "SPY" in prompt
    assert "+0.61%" in prompt  # gap_pct for 421.30 -> 423.85
    assert "85.00" in prompt


def test_generate_briefing_refusal(monkeypatch):
    monkeypatch.setattr(
        briefing.client.beta.messages,
        "create",
        MagicMock(return_value=_text_response(None, stop_reason="refusal")),
    )
    result = briefing.generate_briefing(EVENTS, GAPS, POSITIONS)
    assert result["text"] is None
    assert result["reason"] == "refused"


def test_generate_briefing_rate_limited(monkeypatch):
    err = anthropic.RateLimitError(
        "rate limited",
        response=httpx.Response(status_code=429, request=httpx.Request("POST", "https://api.anthropic.com")),
        body=None,
    )
    monkeypatch.setattr(briefing.client.beta.messages, "create", MagicMock(side_effect=err))
    result = briefing.generate_briefing(EVENTS, GAPS, POSITIONS)
    assert result["text"] is None
    assert "rate_limited" in result["reason"]


def test_generate_briefing_no_positions(monkeypatch):
    mock_create = MagicMock(return_value=_text_response("You're flat."))
    monkeypatch.setattr(briefing.client.beta.messages, "create", mock_create)

    result = briefing.generate_briefing(EVENTS, GAPS, [])

    prompt = mock_create.call_args.kwargs["messages"][0]["content"]
    assert "flat -- no open positions" in prompt
    assert result["text"] == "You're flat."
