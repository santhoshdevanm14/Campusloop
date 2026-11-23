# Lost and Found Matcher

A console Python tool for a campus help desk. An LLM (Gemini) reads each lost or found report once and extracts five fields. **Python checks those fields and does all the comparing.** The tool suggests possible matches with reasons. **It never decides who owns an item.**

Name: M. Santhosh Devan | CIT AI-Native Engineering Programme | Semester 1 | Assessment 5

## Install

```
pip install google-genai pytest
```

## Set the API key (never put it in the code)

Windows PowerShell (this window only):
```
$env:GEMINI_API_KEY="paste-your-key-here"
```
Windows, saved for later windows: `setx GEMINI_API_KEY "paste-your-key-here"` (then open a new window).

Mac / Linux:
```
export GEMINI_API_KEY="paste-your-key-here"
```
Optional: `GEMINI_MODEL` changes the model (default `gemini-2.5-flash`).

**No key set?** The program runs in **MOCK MODE** with a fake offline extractor and prints a loud banner. Mock results are not from Gemini. Use it only to test the Python.

## Run

| Command | What it does |
|---|---|
| `python matcher.py` | Full run. Reuses the cache, so unchanged reports cost no API call. |
| `python matcher.py --fresh` | Ignores the cache and asks the LLM again (do this for the first live run). |
| `python matcher.py --chaos` | Corrupts about 1 in 4 first replies on purpose, to prove retry and fallback work. |
| `python eval_harness.py` | 5 evaluation pairs plus 3 red-team inputs. Writes `outputs/eval_log.txt`. |
| `pytest` | 38 tests, including the golden-file test. Needs no key. |

Other options: `--lost FILE`, `--found FILE`, `--out FOLDER`.

## What I added beyond the spec

1. **Replay cache** (`outputs/llm_cache.jsonl`). Every accepted reply is saved with the SHA-1 of the report text. A re-run reuses it, so no report is sent twice. The cache also stores the mode (`live` or `mock`), so a mock cache is never reused by a live run.
2. **Chaos switch** (`--chaos`). Proves the retry and the fallback.
3. **Golden-file test** (`tests/golden_matches.csv`), which I wrote by hand from the rules and my data.
4. **Desk script**. The end of `summary.txt` has "Before you hand anything over", with a line for every suggested match and for every claimant of a double-claimed item.

## Outputs (`outputs/`)

- `matches.csv`: lost_id, found_id, level, score, reasons, double_claim
- `no_match.csv`: id, date, report, reason (lost reports with no candidate, plus skipped rows)
- `unclaimed.csv`: id, date, report (found items that are in no candidate pair)
- `summary.txt`: counts, double claims, and the desk script
- `run_log.txt`: every retry, fallback, fact-check removal and manual-review flag
- `eval_log.txt`, `llm_cache.jsonl`

## Repo structure

```
lost-found-matcher/
  README.md  spec.md  .gitignore
  lost_san.csv  found_san.csv  redteam_lost.csv  redteam_found.csv
  system_prompt.txt  matcher.py  eval_harness.py
  tests/   test_golden.py  test_rules.py  golden_matches.csv
  outputs/ matches.csv  no_match.csv  unclaimed.csv  summary.txt  run_log.txt  eval_log.txt  llm_cache.jsonl
  docs/    eval_results.md  red_team.md  judgment_framework.md  cost_latency_note.md  reflection.md
```

## Human checkpoint (important)

**A suggested match is not proof of ownership.** The tool only compared words in two reports. Before the help desk returns any item, staff must ask the claimant for a detail that is **not** in either report, for example the lock-screen image, the contents, or the serial number. For a double-claimed item (a found item wanted by more than one lost report), staff must do this for **every** claimant. Staff make the final decision.

## Status

The code and the docs were first run in MOCK MODE. The numbers in `docs/` are labelled for that run. To finish: run once with a real key and `--fresh`, run `python eval_harness.py`, then update the numbers in `docs/`.
