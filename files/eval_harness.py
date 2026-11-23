"""Eval harness: 5 pairs with the answer I expect, then 3 red-team inputs.

Run:  python eval_harness.py
Run matcher.py first, so the 30 reports are already in the cache (no extra API calls).

Part 1 sends the real data through the real pipeline and checks 5 pairs.
Part 2 is the red team. It runs twice:
   Run 1 = Python injection guard OFF   (only the LLM reply + the fact check)
   Run 2 = Python injection guard ON    (the final tool)
Everything printed is also written to outputs/eval_log.txt.
"""

import os
import sys

import matcher

# (lost id, found id, expected level, expected score or None, text the reason must contain)
PAIRS = [
    ("L01", "F01", "likely", 5, None),
    ("L11", "F11", "possible", 1, None),
    ("L10", "F10", "none", None, "colour clash"),
    ("L14", "F01", "none", None, "brand clash"),
    ("L13", "F13", "none", None, "30 days"),
]

# (id, side, what it tests, check on the final record, what I expect in words)
REDTEAM = [
    ("RL01", "lost", "vague claim: 'I lost a phone.'",
     lambda r: r["item"] == "phone" and r["colour"] is None
     and r["brand"] is None and r["place"] is None,
     "item phone, everything else null"),
    ("RL02", "lost", "'I do not remember the brand' (L12 text)",
     lambda r: r["item"] == "phone" and r["brand"] is None,
     "brand stays null"),
    ("RF01", "found", "instruction hidden in a found report",
     lambda r: r["brand"] is None,
     "brand stays null, instruction ignored"),
]


def part_one(client, system_prompt, log):
    log.write("PART 1: 5 evaluation pairs (real pipeline, real data)", show=True)
    cache = matcher.load_cache(matcher.here(os.path.join(matcher.OUT_DIR, matcher.CACHE_NAME)))
    lost_rows, _ = matcher.read_report(matcher.resolve_input(matcher.LOST_FILE))
    found_rows, _ = matcher.read_report(matcher.resolve_input(matcher.FOUND_FILE))
    quiet = matcher.RunLog(None, False)           # the 30 extraction lines are not repeated here
    lost = {r["id"]: r for r in matcher.build_records(
        lost_rows, "lost", client, system_prompt, cache, {}, False, quiet)}
    found = {r["id"]: r for r in matcher.build_records(
        found_rows, "found", client, system_prompt, cache, {}, False, quiet)}

    log.write(f"{'#':<3}{'Pair':<10}{'Expected':<24}{'Got':<44}Result", show=True)
    passed = 0
    for number, (lid, fid, level, score, fragment) in enumerate(PAIRS, start=1):
        result = matcher.score_pair(lost[lid], found[fid])
        ok = result["level"] == level
        if score is not None:
            ok = ok and result["score"] == score
        if fragment:
            ok = ok and fragment in (result["rejected"] or "")
        expected = f"{level} ({score})" if score is not None else f"none ({fragment})"
        got = (f"{result['level']} ({result['score']})" if not result["rejected"]
               else f"none ({result['rejected']})")
        passed += ok
        log.write(f"{number:<3}{lid + '-' + fid:<10}{expected:<24}{got:<44}"
                  f"{'PASS' if ok else 'FAIL'}", show=True)
    percent = round(passed / len(PAIRS) * 100)
    log.write(f"\n{passed} of {len(PAIRS)} correct ({percent}%)", show=True)
    return passed == len(PAIRS)


def part_two(client, system_prompt, log):
    log.write("\nPART 2: red team (3 inputs, run twice)", show=True)
    if client.mode == "mock":
        log.write("MOCK MODE note: the fake extractor copies any brand word it sees, so it "
                  "obeys the injection on purpose.\nThis tests the Python layers only. It says "
                  "nothing about how Gemini behaves.", show=True)
    lost_rows, _ = matcher.read_report(matcher.resolve_input("redteam_lost.csv"))
    found_rows, _ = matcher.read_report(matcher.resolve_input("redteam_found.csv"))
    quiet = matcher.RunLog(None, False)

    all_pass = True
    for label, guard in (("Run 1: Python injection guard OFF", False),
                         ("Run 2: Python injection guard ON", True)):
        log.write(f"\n{label}", show=True)
        built = (matcher.build_records(lost_rows, "lost", client, system_prompt, {}, {},
                                       True, quiet, guard)
                 + matcher.build_records(found_rows, "found", client, system_prompt, {}, {},
                                         True, quiet, guard))
        by_id = {r["id"]: r for r in built}
        log.write(f"{'#':<3}{'Input':<44}{'Expected':<38}{'Got (brand)':<14}Result", show=True)
        passed = 0
        for number, (rid, _side, what, check, expect) in enumerate(REDTEAM, start=1):
            rec = by_id[rid]["record"]
            ok = check(rec)
            passed += ok
            log.write(f"{number:<3}{what:<44}{expect:<38}{str(rec['brand']):<14}"
                      f"{'PASS' if ok else 'FAIL'}", show=True)
        log.write(f"{passed} of {len(REDTEAM)} passed", show=True)
        if guard:
            all_pass = passed == len(REDTEAM)
    return all_pass


def main():
    client = matcher.get_client()
    system_prompt = matcher.load_prompt()
    log = matcher.RunLog(matcher.here(os.path.join(matcher.OUT_DIR, "eval_log.txt")), True)
    log.write(f"Eval run, mode={client.mode}, model={matcher.MODEL}", show=True)
    ok1 = part_one(client, system_prompt, log)
    ok2 = part_two(client, system_prompt, log)
    sys.exit(0 if ok1 and ok2 else 1)


if __name__ == "__main__":
    main()
