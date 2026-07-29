"""Overnight gap computation -- pure logic. Feed it a watchlist's prior
close and pre-market price; get back each ticker's gap %.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GapReport:
    ticker: str
    prior_close: float
    premarket_price: float

    @property
    def gap_pct(self) -> float:
        return (self.premarket_price / self.prior_close - 1) * 100


def synthetic_gaps() -> list[GapReport]:
    """Standing in for a real pre-market quote pull -- Project #01's bars
    table doesn't carry pre-market data, and a live feed (e.g. Alpaca's
    pre-market quotes) isn't in this project's tech list; see the
    README's "Not in scope" note.
    """
    return [
        GapReport("SPY", prior_close=421.30, premarket_price=423.85),
        GapReport("QQQ", prior_close=368.10, premarket_price=364.20),
        GapReport("IWM", prior_close=198.55, premarket_price=198.40),
    ]
