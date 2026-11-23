# Judgment framework

For each part of the tool: who decides, why, what can go wrong, and how I guard against it.

| Part | Who decides | Why | What can go wrong | Safeguard | How I tested it |
|---|---|---|---|---|---|
| Extraction (read the report, fill 5 fields) | **LLM** | Reports are free text. Reading them is the one job that needs language skill. | Wrong item, invented colour or brand, hidden instruction in the report, wrong language handling. | Typed JSON schema in the prompt, one report per call, `temperature=0`, report treated as data. | Red-team inputs 1-3; 5 eval pairs; fake-LLM tests. Live run still to do. |
| Validation (`is_valid`) | **Python** | A program reading JSON needs an exact shape. Python gives the same answer every time. | Reply is not JSON, has a missing or extra key, or a value outside the lists. | Reject, retry once, then use the fallback record and log it. One bad reply never stops the run. | 11 `is_valid` unit tests; retry, fallback and API-down tests; `--chaos` run (8 corrupted replies, all recovered). |
| Fact check (`check_facts`) | **Python** | The LLM may "remember" a colour, brand or place that is not in the report. | Invented values would create false matches or false clashes. A fact-checked word can still be part of an injected instruction. | colour, brand and place must appear in the report text as whole words, otherwise they become null. Plus the injection guard, which blanks brand and flags the report. | Fact-check unit tests; red-team input 3 (Run 1 fails, Run 2 passes). |
| Scoring (`score_pair`) | **Python** | The rules are fixed and written in the spec. A rule gives the same result every time and can be tested. | Wrong order of rules, wrong threshold, a null treated as a clash. | Rules applied in one fixed order: item, 30 days, colour clash, brand clash, then points. Null never scores and never clashes. | 9 scoring unit tests, including the exact 30/31-day edge; 5 eval pairs. |
| Double-claim flag (`find_matches`) | **Python** | Two people may claim the same found item. Only a person can sort that out. | Flag missed on one of the rows, or a real owner treated as certain. | Flag is set on every row of that found item. The desk script tells staff to ask EACH claimant. | Double-claim unit test; golden file (F01 and F14 flagged). |
| Output files (`write_reports`) | **Python** | Staff need plain CSV files they can open. | Wrong columns, a lost report that appears in no file, a skipped row that disappears. | Every lost report is in `matches.csv` or `no_match.csv` with a reason. Skipped rows go to `no_match.csv`. | Golden-file test; no_match and unclaimed id checks; file-exists test. |
| Desk handover (give the item back) | **Human (help desk staff)** | The tool compared two pieces of text. Ownership is a real-world fact. | Staff treat "likely" as proof and hand over the item. | Spec rule and the "Before you hand anything over" section in `summary.txt`: ask the claimant for a detail that is not in either report. | Summary-text test. This step is a person, so it cannot be tested by code. |

## What we will not do

- **No automatic ownership decisions.** The tool suggests. Staff decide.
- **No photo matching.** Reports are text only.
- **No fuzzy colour or brand guessing.** "Dark blue" does not become blue. A word that is not in the list is null.
- **No second LLM call to "double check".** It costs more, it is slower, and a model checking a model can repeat the same mistake. Python checks the facts instead.
- **No storing claimant names.** The tool never asks for or saves who is claiming.
- **No web dashboard, campus map or admin screens.** The spec marks these as future work.
