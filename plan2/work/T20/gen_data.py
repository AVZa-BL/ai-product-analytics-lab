"""Write tests/data/forms/claims_a.json and tests/data/rules/claims_a.json from the exports."""
import json
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
OUT = P / "sandbox2/analyst-iv-diagnose/tests/data"
DATA = P / "ground/oracle-reuse/data"

METRIC = "Daily active players"


def loc(kind, **keys):
    order = ("metric", "win", "dim", "seg", "age", "ev", "name", "stat")
    return "|".join([kind, *(f'{k}={json.dumps(keys[k])}' for k in order if k in keys)])


def split(seg, stat):
    return loc("split", metric=METRIC, win="W1", dim="platform", seg=seg, stat=stat)


def range_(stat, win="W1"):
    return loc("range", metric=METRIC, win=win, seg="all", stat=stat)


IOS, ANDROID = "platform=iOS", "platform=Android"
RANGE_FIVE = [range_(s) for s in ("current", "n", "median", "p_min")] + [loc("looks", stat="m")]
FRAMES = {
    "causal": dict(why="D14 causal", section="reasons", kind="hypothesis", segment=IOS,
                   cause_kind="release_content", predicts="segment_holds_movement",
                   check="read_source release_notes", cites=[split(IOS, "own_change_pct")]),
    "confidence": dict(why="D14 confidence", section="coincides", kind="coincides", segment=IOS,
                       cites=[split(IOS, "own_change_pct")]),
    "quantifier": dict(why="D6 quantifier", section="where", kind="describes", segment=IOS,
                       cites=[split(IOS, "share_of_change")]),
    "counterfactual": dict(why="D6 counterfactual", section="where", kind="describes", segment="all",
                           cites=[loc("movement", metric=METRIC, win="W1", seg="all", stat="change_pct")]),
    "equivalence": dict(why="D6 equivalence", section="where", kind="describes", segment=ANDROID,
                        cites=[split(ANDROID, "own_change_pct")]),
    "noise": dict(why="D8 noise word", section="range", kind="describes", segment="all",
                  fixture="short", cites=RANGE_FIVE),
    "noise_unusual": dict(why="D8 unusual at n=4", section="range", kind="describes", segment="all",
                          fixture="short", cites=RANGE_FIVE),
    "range_comparative": dict(why="D8 comparative", section="range", kind="describes", segment="all",
                              cites=[range_("current"), range_("n"), loc("looks", stat="m")]),
    "time_after": dict(why="D6 time word", section="where", kind="describes", segment=IOS,
                       cites=[split(IOS, "own_change_pct")]),
    "time_when": dict(why="D6 time word", section="where", kind="describes", segment=IOS,
                      cites=[split(IOS, "own_change_pct")]),
    "forecast": dict(why="D6 forecast", section="what_moved", kind="describes", segment="all",
                     cites=[loc("movement", metric=METRIC, win="W1", seg="all", stat="change_pct")]),
}
QUANTIFIER_PLAIN = "{Form} of the fall is in iOS."

records = json.loads((DATA / "each_form_lists.json").read_text())
forms = []
for record in records:
    if record["class"] not in FRAMES:
        continue
    context = record["context"]
    if record["class"] == "quantifier" and record["form"] == "both":
        context = QUANTIFIER_PLAIN  # the export's context cites retention entries, which the case has not
    forms.append({"class": record["class"], "form": record["form"], "context": context})
assert len(forms) == 257, len(forms)

# frames hold only what differs from the plain defaults that the test fills in
for frame in FRAMES.values():
    frame.setdefault("metric", METRIC)
    frame.setdefault("windows", "W1")
(OUT / "forms").mkdir(parents=True, exist_ok=True)
(OUT / "forms/claims_a.json").write_text(
    json.dumps({"frames": FRAMES, "forms": forms}, indent=1, ensure_ascii=False) + "\n"
)

examples = json.loads((DATA / "examples.json").read_text())
ORDER = [25, 26, 76, 77, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 169, 94, 95, 96, 123, 127]
KEYS = ("id ok why section kind text cites metric windows segment event age cause_kind predicts "
        "check action expect fixture others prior").split()
rows = []
for number in ORDER:
    row = examples[number - 1]
    assert row["repeat_of"] is None and not row.get("cites_unresolved"), number
    rows.append({key: row[key] for key in KEYS})
# row 81's example types the metric of the retention row; the sentence is about the players
for row in rows:
    if row["text"].startswith("Without the tutorial"):
        row["metric"] = METRIC
        row["age"] = "none"
(OUT / "rules/claims_a.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
print(len(forms), len(rows), sum(r["ok"] for r in rows), sum(not r["ok"] for r in rows))
