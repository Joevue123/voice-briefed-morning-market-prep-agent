"""Current open positions -- pure data, shaped like Project #34's
positions_source.py. Synthetic here since this project's tech list has
no PostgreSQL/live account wiring; see the README's "Not in scope" note.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Position:
    ticker: str
    qty: float
    market_value: float
    unrealized_pnl: float


def synthetic_positions() -> list[Position]:
    return [
        Position("SPY", qty=10, market_value=4213.00, unrealized_pnl=85.00),
        Position("QQQ", qty=-5, market_value=-1840.50, unrealized_pnl=-42.30),
    ]
