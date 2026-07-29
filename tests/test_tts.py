from unittest.mock import MagicMock

import pytest

import tts


def test_synthesize_raises_on_empty_text(tmp_path):
    with pytest.raises(ValueError):
        tts.synthesize("   ", str(tmp_path / "out.mp3"))


def test_synthesize_calls_gtts_with_correct_args(monkeypatch, tmp_path):
    fake_instance = MagicMock()
    fake_gtts_cls = MagicMock(return_value=fake_instance)
    monkeypatch.setattr(tts, "gTTS", fake_gtts_cls)

    out_path = str(tmp_path / "briefing.mp3")
    tts.synthesize("Good morning, here's your briefing.", out_path, lang="en")

    fake_gtts_cls.assert_called_once_with(text="Good morning, here's your briefing.", lang="en")
    fake_instance.save.assert_called_once_with(out_path)
