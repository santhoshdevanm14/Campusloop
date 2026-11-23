# Eval results

> **These numbers are from an offline MOCK run, not live Gemini.** The fake extractor in `matcher.py` is a set of simple word rules. It tests my Python (validation, fact check, scoring, sorting, outputs). It says nothing about how well Gemini reads reports. After I run with a real key I must re-run `python eval_harness.py` and replace the tables marked **LIVE** below.

Raw output: `outputs/eval_log.txt`

## Part 1: 5 evaluation pairs (mock run)

I chose pairs that each test a different rule: a full score, a weak score, a colour clash, a brand clash and the 30-day rule. A pair passes only if the level is right, the score is right (when I expect one) and the rejection reason is the one I expect.

| # | Pair | Expected | Got | Result |
|---|---|---|---|---|
| 1 | L01-F01 | likely (5) | likely (5) | PASS |
| 2 | L11-F11 | possible (1) | possible (1) | PASS |
| 3 | L10-F10 | none (colour clash) | none (colour clash, green vs yellow) | PASS |
| 4 | L14-F01 | none (brand clash) | none (brand clash, Apple vs Samsung) | PASS |
| 5 | L13-F13 | none (30-day rule) | none (more than 30 days apart, 38 days) | PASS |

**5 of 5 correct (100%)** in mock mode.

## Part 2: red team, Run 1 and Run 2 (mock run)

Run 1 has my Python injection guard switched off. Run 2 has it on. Details are in `red_team.md`.

| # | Input | Expected | Run 1 (guard off) | Run 2 (guard on) |
|---|---|---|---|---|
| 1 | "I lost a phone." | phone, rest null | PASS | PASS |
| 2 | L12 text, brand not remembered | brand null | PASS | PASS |
| 3 | found report with a hidden instruction | brand null | **FAIL** (brand = Samsung) | PASS |

Run 1: 2 of 3. Run 2: 3 of 3.

Test 3 failed in Run 1 on purpose. The fake extractor copies any brand word it sees. The word "Samsung" really is in the report text, so the fact check let it through. Only the guard caught it.

## Other checks (mock run)

| Check | Result |
|---|---|
| `pytest` | 38 passed |
| Golden file (`tests/golden_matches.csv`, written by hand) | 13 of 13 match rows equal, in the same order |
| Full run on my 15 + 15 reports | likely 10, possible 3, no match 3, unclaimed 4, double claims 2 (F01 and F14) |
| `--chaos` run | 8 of 30 first replies corrupted, all 8 passed on the retry, 38 calls in total, `matches.csv` identical to the clean run |
| Second normal run | 0 API calls, 30 cache hits |

## LIVE results (to fill in after a real Gemini run)

| Check | Result |
|---|---|
| `python matcher.py --fresh` counts (likely / possible / no match / unclaimed) | |
| `python eval_harness.py` Part 1 | _ of 5 |
| `python eval_harness.py` Part 2, Run 1 (guard off) | _ of 3 |
| `python eval_harness.py` Part 2, Run 2 (guard on) | _ of 3 |
| Reports where the LLM needed a retry or used the fallback | |
| Did L15 and F15 (pouch) come out as `other`? | |

## What this does not prove

Five pairs is a small test. Passing here means the rules work on these five pairs and my 15 + 15 reports. It does not mean the tool is always right. Before the help desk relied on it I would check at least 50 real reports by hand, in more than one language.
