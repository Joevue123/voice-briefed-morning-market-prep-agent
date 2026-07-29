from econ_calendar import EconEvent, get_todays_events


def test_returns_nonempty_list_of_events():
    events = get_todays_events()
    assert len(events) > 0
    assert all(isinstance(e, EconEvent) for e in events)


def test_events_have_time_name_and_impact():
    for e in get_todays_events():
        assert e.time_et
        assert e.name
        assert e.impact in ("high", "medium", "low")
