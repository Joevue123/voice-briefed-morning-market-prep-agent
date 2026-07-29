from risk_exposure import Position, synthetic_positions


def test_synthetic_positions_returns_list_of_positions():
    positions = synthetic_positions()
    assert len(positions) > 0
    assert all(isinstance(p, Position) for p in positions)


def test_positions_have_expected_fields():
    for p in synthetic_positions():
        assert p.ticker
        assert isinstance(p.qty, (int, float))
        assert isinstance(p.market_value, (int, float))
        assert isinstance(p.unrealized_pnl, (int, float))
