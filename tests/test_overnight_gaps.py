import pytest

from overnight_gaps import GapReport, synthetic_gaps


def test_gap_pct_positive_gap():
    g = GapReport("SPY", prior_close=100.0, premarket_price=102.0)
    assert g.gap_pct == pytest.approx(2.0)


def test_gap_pct_negative_gap():
    g = GapReport("QQQ", prior_close=100.0, premarket_price=97.0)
    assert g.gap_pct == pytest.approx(-3.0)


def test_gap_pct_flat():
    g = GapReport("IWM", prior_close=50.0, premarket_price=50.0)
    assert g.gap_pct == pytest.approx(0.0)


def test_synthetic_gaps_returns_nonempty_list():
    gaps = synthetic_gaps()
    assert len(gaps) > 0
    assert all(isinstance(g, GapReport) for g in gaps)
