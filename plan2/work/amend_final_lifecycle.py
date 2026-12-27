"""Amendment of final.json after the lifecycle rule (idempotent, with a backup): a failed `partial_window` also withholds the
`W1` lifecycle entries.

* user_decisions gets Q4, an assumption the owner can overturn (the plan is written assuming the recommended option).
* T32, the first task that writes lifecycle entries, gets one note: no rule of its own, the entries are held back by the table
  of checks (T05) and the ledger test of T07. Refuses a task that has started (its writer has read its entry).

Writes final.json in its exact form (json.dumps(indent=1, ensure_ascii=False), no final newline).
"""
import json
import os
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
FINAL = P2 / "final.json"
BACKUP = P2 / "work" / "patches" / "final.json.before-lifecycle"
MARK = "Review note from the lead (lifecycle under a failed partial window):"

Q4 = {
    "id": "Q4",
    "question": "Should a failed partial-window check also withhold the lifecycle of the current window?",
    "why_it_matters": (
        "The contract's table of data checks (6) says that a failed `partial_window` withholds \"the `W1` entries\". The lifecycle has a "
        "`W1` transition from the base window to the current one (4.8 and 4.1), which ends on the last day of the current window: when "
        "that day holds partial data, the counts of the transition are biased (churned too high, new, retained and resurrected too low). The "
        "contract's own fixture for the failure lists eight families and no lifecycle, but its case is a week-over-week mean of daily "
        "values, where the lifecycle is not offered (4.8), so the fixture neither confirms nor excludes it."
    ),
    "options": [
        {
            "label": "Withhold the lifecycle of the current window too",
            "consequence": (
                "The row of `partial_window` in the table of checks holds the nine entry families and `lifecycle` (all `W1` entries); when the "
                "current window is partial (a single-day pair, or a week of a weekly distinct count), the new, retained, resurrected and churned counts and the quick ratio of "
                "the transition are withheld and cannot be cited. The tests of T05 and T07 pin it."
            ),
        },
        {
            "label": "Withhold the nine entry families only",
            "consequence": (
                "The row of `partial_window` holds the nine entry families (the eight of the fixture and the funnel); the lifecycle of a partial last day "
                "stays citable, with the counts of that day short. The row of the table and the lines of the tests of T05 and T07 that "
                "name the lifecycle change back."
            ),
        },
    ],
    "recommended": "Withhold the lifecycle of the current window too",
    "reason": (
        "The contract says the `W1` entries and defines the lifecycle's `W1` as a transition that ends on the partial day; reading its "
        "eight-family fixture as the whole rule would let a short day pass as churn."
    ),
    "tasks_affected": ["T05", "T07", "T11", "T32"],
}

T32_NOTE = (
    "A failed `partial_window` also withholds the `lifecycle` entries of the current pair (`W1`): that is one row of the table of "
    "checks that T05 wrote in quality.py, and the ledger test of T07 pins every pair of a family and a window, so the entries that "
    "this task adds are held back with no rule of their own. Write them under the window key of their transition (`W1` for the base "
    "window to the current one, `W0` for the one before it) and do not add a second hold-back. A test of yours that runs a players "
    "file on a day pair whose header has a `data_through` before the last day may assert that the lifecycle rows of the current pair "
    "read withheld; add no run only for that."
)


def main() -> None:
    raw = FINAL.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in the expected form"
    started = {p.name.split(".")[0] for p in (P2 / "status").glob("T*.log")}
    changed = []
    if not any(q.get("id") == "Q4" for q in data["user_decisions"]):
        data["user_decisions"].append(Q4)
        changed.append("user_decisions: +Q4")
    t32 = next(t for t in data["tasks"] if t["id"] == "T32")
    if T32_NOTE not in t32["writer_notes"]:
        assert "T32" not in started, "T32 has started: its writer has read its entry"
        t32["writer_notes"] = t32["writer_notes"].rstrip() + f"\n\n{MARK} {T32_NOTE}"
        changed.append("T32: +note")
    if not changed:
        print("nothing to change")
        return
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    if not BACKUP.exists():
        shutil.copyfile(FINAL, BACKUP)
    out = json.dumps(data, indent=1, ensure_ascii=False)
    tmp = FINAL.with_suffix(".json.tmp")
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, FINAL)
    print("\n".join(changed))


if __name__ == "__main__":
    sys.exit(main())
