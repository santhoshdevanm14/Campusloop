# Cost and latency note

> **Counts below are real, from my mock runs. Latency is NOT meaningful yet** because the fake extractor answers in 0 ms. I must fill in the LIVE section after one real run.

## Number of LLM calls

| Situation | LLM calls |
|---|---|
| Normal run (15 lost + 15 found, nothing cached) | **30** (one per report) |
| Worst case if every first reply is bad | 60 (each report retried once) |
| `--chaos` run (8 first replies corrupted on purpose) | 38 (30 + 8 retries) |
| Second normal run (cache) | **0** (30 cache hits) |
| `--fresh` run | 30 |
| `python eval_harness.py` after `matcher.py` | 0 for Part 1 (cache). Part 2 sends 3 red-team reports, twice, so 6 calls in live mode. |

## Why one call per report is enough

My data has 15 lost and 15 found reports. Comparing every lost report with every found report is 15 x 15 = **225 pairs**. If the LLM compared pairs it would need 225 calls, and the cost would grow with the square of the number of reports. The LLM reads each report once (30 calls) and Python compares all 225 pairs for free, instantly and with the same answer each time. With 100 + 100 reports this is 200 calls, not 10,000.

## Latency

| Measure | Mock run | LIVE run (to fill in) |
|---|---|---|
| Average `latency_ms` per report | 0 | |
| Slowest report | 0 ms | |
| Total time for a normal run | 0.0 s | |
| Time for a cached second run | 0.0 s | |

Command for the average after a live run (from the repo folder):

```
python -c "import json;r=[json.loads(l) for l in open('outputs/llm_cache.jsonl')];print(sum(x['latency_ms'] for x in r)/len(r))"
```

`latency_ms` is the time for one report including any retry. The calls run one after another. That is fine for 30 reports. For thousands of reports I would run calls in parallel, but I will not do that now because it adds complexity the spec does not need.

## Cost

I have not measured token counts or price. After the live run I will read the usage page of my Gemini account for the 30 calls and write the number here: ______. The cache means a re-run costs nothing unless I use `--fresh` or change a report.
