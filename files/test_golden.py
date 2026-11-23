"""Golden-file test.

tests/golden_matches.csv was written BY HAND from the spec rules and my own CSV data
(not copied from the program output). If this test fails, either the code or my
hand-check is wrong, so check both.

This test always uses the offline MockClient, so it tests the Python rules
(validation, fact check, scoring, sorting, double claims, output files),
not Gemini.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matcher  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run(tmp_path):
    matcher.run_pipeline(matcher.resolve_input(matcher.LOST_FILE),
                         matcher.resolve_input(matcher.FOUND_FILE),
                         str(tmp_path), matcher.MockClient(), matcher.load_prompt())
    return tmp_path


def test_matches_equal_golden_file(tmp_path):
    out = run(tmp_path)
    got = read_csv(os.path.join(out, "matches.csv"))
    want = read_csv(os.path.join(HERE, "golden_matches.csv"))
    assert len(got) == len(want)
    for g, w in zip(got, want):          # same rows in the same order
        for col in ("lost_id", "found_id", "level", "score", "double_claim"):
            assert g[col] == w[col], (g, w)


def test_no_match_and_unclaimed_ids(tmp_path):
    out = run(tmp_path)
    no_match = {r["id"] for r in read_csv(os.path.join(out, "no_match.csv"))}
    unclaimed = {r["id"] for r in read_csv(os.path.join(out, "unclaimed.csv"))}
    assert no_match == {"L10", "L13", "L15"}
    assert unclaimed == {"F10", "F12", "F13", "F15"}


def test_summary_counts_and_desk_script(tmp_path):
    out = run(tmp_path)
    text = open(os.path.join(out, "summary.txt"), encoding="utf-8").read()
    assert "Likely matches:           10" in text
    assert "Possible matches:         3" in text
    assert "Reports with no match:    3" in text
    assert "Unclaimed found items:    4" in text
    assert "F01 is wanted by L01, L12" in text
    assert "F14 is wanted by L12, L14" in text
    assert "ask EACH claimant" in text
    assert "NOT proof of ownership" in text


def test_all_four_output_files_exist(tmp_path):
    out = run(tmp_path)
    for name in ("matches.csv", "no_match.csv", "unclaimed.csv", "summary.txt",
                 "run_log.txt", "llm_cache.jsonl"):
        assert os.path.exists(os.path.join(out, name)), name
