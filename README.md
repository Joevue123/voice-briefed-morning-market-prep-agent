# Voice-Briefed Morning Market Prep Agent

Pre-market prep normally means checking the econ calendar, scanning overnight
gaps on the watchlist, and pulling up open positions -- three separate
sources, checked by hand, every morning. This consolidates all three into one
spoken briefing: Claude turns the raw data into a short, natural-sounding
script, and it gets synthesized to an MP3 a trader can listen to while making
coffee instead of reading three dashboards.

**Not in scope: live data wiring.** This project's tech list
(`Python, Claude API, Text-to-Speech`) has no PostgreSQL and no live broker
connection, so -- matching the pattern used by #37, #43, and #46 -- the three
inputs are synthetic/self-contained rather than pulled from a live source:

- `econ_calendar.py` stands in for Project #04's real econ-news-feed pull.
- `overnight_gaps.py` stands in for a real pre-market quote feed (Project
  #01's bars table doesn't carry pre-market data, and Alpaca's pre-market
  quotes aren't in this project's tech list).
- `risk_exposure.py` stands in for a live account snapshot, shaped like
  Project #34's position data.

Each module is a small, swappable seam -- a real deployment would replace the
`synthetic_*()` function bodies with real fetches without touching
`briefing.py`, `tts.py`, or `morning_prep.py`.

## Setup

```bash
cp .env.example .env   # fill in ANTHROPIC_API_KEY
pip install -r requirements-dev.txt
```

## Usage

```bash
python morning_prep.py --out briefing.mp3
```

```
=== Morning Briefing ===

Good morning. Here's your prep for the day: the CPI core year-over-year
print lands at 8:30 Eastern, and that's a high-impact one, so expect some
volatility right out of the gate. The ISM Manufacturing PMI follows at
10, and the FOMC minutes drop at 2 this afternoon. On the watchlist, SPY
gapped up about six tenths of a percent overnight, sitting around 423.85
after closing at 421.30 -- a modest gap higher heading into the CPI print.
As for your book, you're long 10 shares of SPY, up 85 dollars unrealized.
Good luck out there.

Audio saved to briefing.mp3
```

*(The gap and position figures above are the real numbers the synthetic
data modules produce; the wording of the briefing itself is illustrative
of what Claude returns, not a captured transcript -- this sandbox has no
`ANTHROPIC_API_KEY`, so the LLM call couldn't be exercised live here. The
TTS half of the pipeline **was** verified live: `tts.synthesize()` was run
for real against gTTS's endpoint and produced a genuine playable MP3.)*

## How it works

1. **`econ_calendar.py`, `overnight_gaps.py`, `risk_exposure.py`** -- three
   small, independent data modules, each a synthetic stand-in for a real
   source (see "Not in scope" above). `overnight_gaps.py`'s `GapReport.gap_pct`
   is the one bit of real logic here (`(premarket / prior_close - 1) * 100`).
2. **`briefing.py`** -- `generate_briefing()` assembles the three inputs into
   a prompt and asks Claude for a spoken-style script (no markdown, no
   bullets, conversational). Same `claude-opus-5` + exception-handling shape
   as Project #41's `analyst.py`: `RateLimitError` / `APIStatusError` /
   `APIConnectionError` each map to a `reason` string, and a `stop_reason ==
   "refusal"` response is treated as a non-error empty result rather than
   raising.
3. **`tts.py`** -- `synthesize()` wraps [gTTS](https://pypi.org/project/gTTS/)
   (Google Translate's TTS endpoint). Chosen over a local engine like
   `pyttsx3`/espeak because gTTS needs no system-level binary and no API key
   -- just network access -- which makes it the more portable choice across
   deployment environments.
4. **`morning_prep.py`** -- CLI that wires the three data sources into
   `generate_briefing()`, then `synthesize()`s the result to an MP3, printing
   the script to the terminal either way.

## Tests

```bash
pytest -v
```

- `test_econ_calendar.py`, `test_risk_exposure.py` -- the synthetic data
  shape (non-empty, well-formed fields).
- `test_overnight_gaps.py` -- `gap_pct`'s arithmetic (positive, negative,
  flat) plus the synthetic data shape.
- `test_briefing.py` -- `client.beta.messages.create` monkeypatched: a
  normal result, a refusal, a rate limit, and that the econ/gap/position data
  actually reaches the prompt (including the flat-book "no open positions"
  wording).
- `test_tts.py` -- the empty-text guard (no network needed), and `gTTS`
  itself monkeypatched to prove `synthesize()` calls it with the right text,
  language, and output path -- the test suite never makes a real network
  call.
- `test_morning_prep.py` -- `generate_briefing`/`synthesize` monkeypatched:
  the success path, the "no briefing generated -> skip synthesis" path, and
  both of `main()`'s print paths.

## Notes

- gTTS talks to an unofficial Google Translate endpoint rather than a
  contracted API, which is why it needs no key -- the trade-off, documented
  honestly, is that it's not a production SLA-backed provider. A production
  deployment wanting that guarantee would swap in a contracted TTS API (e.g.
  Amazon Polly, ElevenLabs) behind the same `synthesize()` signature.
- Verified manually (outside the automated suite, since it needs real
  network access) that `tts.synthesize()` produces a valid playable MP3:
  `file` reported "MPEG ADTS, layer III, v2, 64 kbps, 24 kHz, Monaural" on
  the output. The Claude call itself wasn't exercised live in this
  environment -- no `ANTHROPIC_API_KEY` was available -- so `briefing.py`'s
  correctness rests on the mocked test suite, same honesty boundary as the
  DB-dependent tests in earlier projects that couldn't reach a live
  Postgres.
