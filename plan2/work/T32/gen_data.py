import json
M = "Active players in the window"
DAILY = "Daily active players"


def loc(stat, win="W1"):
    return f'lifecycle|metric="{M}"|win="{win}"|seg="all"|stat="{stat}"'


DATES = 'window|win="W1"|stat="dates"'
LATE = 'check|name="late_arriving_data"|stat="state"'


def row(id_, ok, why, section, text, cites, *, metric, segment, fixture):
    return {
        "id": id_, "ok": ok, "why": why, "section": section, "kind": "describes", "text": text,
        "cites": cites, "metric": metric, "windows": "W1", "segment": segment, "event": "none",
        "age": "none", "cause_kind": "none", "predicts": "none", "check": "none",
        "action": "none", "expect": None, "fixture": fixture, "others": None, "prior": [],
    }


def players(id_, ok, why, text, cites):
    return row(id_, ok, why, "where", text, cites, metric=M, segment="all", fixture="daypair")


rows = [
    row(
        "D2-counts", True, "", "what_moved",
        "3 checks could not be run: partial window, late-arriving data and definition or tracking change.",
        ['check|name="(all)"|stat="n_not_checkable"',
         'check|name="partial_window"|stat="state"',
         'check|name="late_arriving_data"|stat="state"',
         'check|name="definition_or_tracking_change"|stat="state"'],
        metric=DAILY, segment="none", fixture="case",
    ),
    players("D19-lifecycle", True, "",
            "New players were 601 on 2026-11-29, against 965 in the previous transition.",
            [loc("new"), loc("new_previous"), DATES]),
    players("D19-lifecycle", True, "",
            "5,589 of the 5,997 players active on 2026-11-22 were inactive on 2026-11-29 "
            "(churned in this table's sense); late-arriving data could not be checked.",
            [loc("churned"), loc("active_before"), DATES, LATE]),
    players("D19-lifecycle", False, "D19 retention word",
            "5,589 players left the game between 2026-11-22 and 2026-11-29.",
            [DATES, loc("churned")]),
    players("D19-lifecycle", False, "D19 churn without the check",
            "5,589 of the 5,997 players active on 2026-11-22 had churned by 2026-11-29.",
            [loc("churned"), loc("active_before"), DATES]),
]
rows[0]["windows"] = "W1"
with open("tests/data/rules/lifecycle.json", "w") as f:
    f.write(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")

FORMS = ["hazard", "survival", "churn faster", "lifetime", "left the game", "players left",
         "quit", "lost for good", "gone for good", "abandoned", "individual players",
         "individual users", "final", "settled", "locked"]
data = {
    "frames": {
        "retention_lifecycle": {
            "why": "D19 retention word", "section": "where", "kind": "describes",
            "segment": "all", "fixture": "daypair", "cites": [loc("new"), DATES],
            "metric": M, "windows": "W1",
            "context": "New players were 601 on 2026-11-29, against 965 in the previous "
                       "transition, and the word {form} stands in this sentence.",
        }
    },
    "forms": [{"class": "retention_lifecycle", "form": f} for f in FORMS],
}
with open("tests/data/forms/retention_refused.json", "w") as f:
    f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
