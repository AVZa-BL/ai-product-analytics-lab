import json
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
p = ROOT / "final.json"
raw = p.read_text(encoding="utf-8")
data = json.loads(raw)
assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "round trip fails: do not write"
R = data["spec_refinements"]
assert len(R) == 22

# the record of the parameters family says the contract is silent where it is not
rec = [e for e in R if e["spec_text"].startswith("Contract 3.4, `parameters`: every parameter of section 5")]
assert len(rec) == 1
rec[0]["issue"] = ("Contract 5 says that every parameter is printed in the `parameters` entries, and its table holds one row of two inputs "
                   "(`retention.lag_days` and `retention.ages`) and one row that is a set of levels; the contract does not say in which order the entries stand.")
rec[0]["plan_wording"] = ("The `parameters` family holds 20 entries: the 14 single-value rows of section 5 in the order of its table, then the six lists of 7.4 in its order. "
                          "Three names of the table, `retention.lag_days`, `retention.ages` and the interval levels, are read by the header or printed by the retention "
                          "entries, so they are not `parameters` entries.")

R.extend([
    {
        "spec_text": "Contract 3.4, `split`: `cuts` among the statistics of an additive dimension; contract 9.5: the blocker `reversal` per dimension.",
        "issue": "The contract lists `cuts` for an additive dimension only, and a ratio dimension folds its rest into `(other)`; it lists the flag `reversal` for the crossed cells and words the blocker per dimension.",
        "plan_wording": "The whole of a ratio dimension has a `cuts` entry (the number of values beyond the top), which the blocker `segments_outside_top` reads; the crossed cells of a ratio have no cut and no `cuts`; the blocker `reversal` is raised for the crossed cells as for a dimension.",
    },
    {
        "spec_text": "Contract 6, `rows_complete`: no missing period between the first and the last, no duplicate row, every cell present in every period, funnel steps nested.",
        "issue": "The contract does not say what the check does with a row that has a numerator and no denominator, or with a step that the header names and no period holds.",
        "plan_wording": "`rows_complete` also finds a row with a numerator and no denominator and a step of the header that no period has; its count of problems includes both.",
    },
    {
        "spec_text": "Contract 4.5: the reversal is `yes` when `R` moves against the rate of every segment with a non-zero base denominator.",
        "issue": "Read to the letter the rule includes a segment that leaves, whose rate change is 0 by the entry and exit rule, so a reversal could never stand beside one; it also says nothing of a single segment.",
        "plan_wording": "The reversal is `yes` when at least two segments have a denominator in both windows and the overall rate moves against the rate of every one of them; segments of one window only are not compared and one compared segment is not a reversal. The reading is the plan's own and has not been confirmed with the owner.",
    },
    {
        "spec_text": "Contract 4.1: the value of a window of a ratio is the sum of the numerators over the sum of the denominators.",
        "issue": "A day whose denominator is 0 has no rate; read literally the sums keep it in its window, and the range of the series would rest on a day without a rate.",
        "plan_wording": "A window that holds such a day is not whole: a pair of windows with one has no range and the history of the series stops at the first window that has one. No blocker names the case.",
    },
])
assert len(R) == 26
out = json.dumps(data, indent=1, ensure_ascii=False)
assert json.loads(out) == data
p.write_text(out, encoding="utf-8")
print("final.json: spec_refinements", len(R))
