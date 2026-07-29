from unittest.mock import MagicMock

import morning_prep


def test_run_success(monkeypatch, tmp_path):
    monkeypatch.setattr(
        morning_prep, "generate_briefing", MagicMock(return_value={"text": "Good morning.", "reason": None})
    )
    mock_synth = MagicMock()
    monkeypatch.setattr(morning_prep, "synthesize", mock_synth)

    out_path = str(tmp_path / "briefing.mp3")
    result = morning_prep.run(out_path)

    assert result["text"] == "Good morning."
    assert result["audio_path"] == out_path
    mock_synth.assert_called_once_with("Good morning.", out_path)


def test_run_no_briefing_skips_synthesis(monkeypatch, tmp_path):
    monkeypatch.setattr(
        morning_prep, "generate_briefing", MagicMock(return_value={"text": None, "reason": "refused"})
    )
    mock_synth = MagicMock()
    monkeypatch.setattr(morning_prep, "synthesize", mock_synth)

    result = morning_prep.run(str(tmp_path / "briefing.mp3"))

    assert result["text"] is None
    assert result["reason"] == "refused"
    mock_synth.assert_not_called()


def test_main_prints_briefing_and_audio_path(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(
        morning_prep,
        "run",
        MagicMock(return_value={"text": "Good morning.", "reason": None, "audio_path": "briefing.mp3"}),
    )
    monkeypatch.setattr("sys.argv", ["morning_prep.py"])

    morning_prep.main()

    captured = capsys.readouterr()
    assert "Good morning." in captured.out
    assert "briefing.mp3" in captured.out


def test_main_prints_failure_reason(monkeypatch, capsys):
    monkeypatch.setattr(
        morning_prep, "run", MagicMock(return_value={"text": None, "reason": "refused"})
    )
    monkeypatch.setattr("sys.argv", ["morning_prep.py"])

    morning_prep.main()

    captured = capsys.readouterr()
    assert "Could not generate a briefing" in captured.out
    assert "refused" in captured.out
