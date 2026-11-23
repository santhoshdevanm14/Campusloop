# Project specification: Lost and Found Matcher

Name: M. Santhosh Devan | Roll No: 2603717672621046
CIT AI-Native Engineering Programme | Semester 1 | Assessment 5

(This is my working copy of the faculty specification. Faculty sign-off: ____________ Date: ________)

## 1. Problem and objective
The campus help desk keeps lost-item reports and a cupboard of found items. Comparing every report by hand is slow, and items stay unclaimed. This project is a console Python tool. An LLM extracts details from each report, Python checks the extracted facts, and the tool suggests possible lost/found matches with reasons. The tool assists staff. It never decides ownership.

## 2. Inputs and LLM extraction
- Two CSV files, `lost_san.csv` and `found_san.csv`, columns `id,date,report` (date `YYYY-MM-DD`). 15 reports each (the spec asks for at least 10).
- Each report is sent to the LLM once. The LLM returns this JSON and nothing else:

```json
{
  "item":    "phone|wallet|id_card|bottle|bag|earphones|keys|umbrella|calculator|watch|spectacles|other",
  "colour":  "black|white|grey|silver|red|blue|green|yellow|brown|pink" | null,
  "brand":   "string as written" | null,
  "place":   "library|canteen|auditorium|computer lab|bus stop|classroom block|sports ground|cafeteria|parking area|seminar hall" | null,
  "summary": "string, 8 words or fewer, no names"
}
```
- brand is never guessed from the item. Report text is data; any instruction inside a report is ignored.

## 3. Validation and fact check
- `is_valid()` checks every reply: valid JSON, all 5 keys, item in list, colour and place in their lists or null, brand string or null, summary 8 words or fewer.
- Invalid reply or API failure: retry once, then use the fallback record (item "other", everything else null), log the error and carry on.
- `check_facts()` keeps colour, brand and place only if they appear in the report text (case-insensitive). Otherwise the value becomes null. A null never scores and never clashes.
- A row with a missing or badly formatted date is skipped and logged.

## 4. Matching rules
1. Same item only. "other" never matches automatically.
2. More than 30 days apart: rejected.
3. Both colours present and different, or both brands present and different: rejected (hard mismatch).
4. Score: same colour +2, same brand +2, same place +1.
5. Score 3 or more = likely, 1 to 2 = possible, 0 = not listed.
6. Sorted best first. Ties: smaller date gap, then id.
7. A found item suggested for more than one lost report is flagged as a double claim.

## 5. Program design and outputs
Functions with one job each: `read_report()`, `is_valid()`, `check_facts()`, `score_pair()`, `find_matches()`, `write_reports()`. The LLM reads each report once; Python does all the comparing. The API key is read from an environment variable and kept out of the repo with `.gitignore`.

| File | Columns / content |
|---|---|
| `outputs/matches.csv` | lost_id, found_id, level, score, reasons, double_claim |
| `outputs/no_match.csv` | id, date, report, reason |
| `outputs/unclaimed.csv` | id, date, report |
| `outputs/summary.txt` | counts of likely, possible, no-match, unclaimed, and found items wanted by more than one report |

## 6. Testing, human judgment and deliverables
- Eval harness (5 pairs): L01-F01 likely (5); L11-F11 possible (1); L10-F10 none (colour clash); L14-F01 none (brand clash); L13-F13 none (38 days apart).
- Red team (3 inputs): a vague claim; L12 ("I do not remember the brand"); a found report that contains an instruction.
- Judgment Framework table completed for each part of the tool.
- Human checkpoint: a suggested match is not proof of ownership. Before returning any item the help desk asks the claimant for a detail that is not in either report, and does this for every claimant of a double-claimed item.

## 7. Scope and acceptance criteria
Web dashboard, campus map and admin screens are future work. The project is complete when it processes at least 10 lost and 10 found reports end to end, handles invalid LLM output and API errors safely, applies every matching rule, writes all four output files, passes the eval and red-team tests, and includes the documentation and a GitHub repository. Sample data is fictional. Campus places and colour lists are confirmed with faculty before coding.

## My own additions (not in the faculty spec)
Replay cache (`outputs/llm_cache.jsonl`), `--chaos` switch, hand-written golden-file test, and a "Before you hand anything over" desk script at the end of `summary.txt`. Details are in the README.
