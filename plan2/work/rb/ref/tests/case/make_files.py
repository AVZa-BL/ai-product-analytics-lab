"""Write the input files of the Tiny Kingdoms case from the generator (seed 44, UA pause 0.50).

The files are the header, the brief, the breakdown (98 days, platform x country, with a (total)
row), the two-week retention table (D1 and D7), the change log and the players file (three weeks,
three columns).

    python3 -B make_files.py [OUT_DIR]

OUT_DIR defaults to ./data next to this file; give a folder outside the repository, because the
players file is several megabytes. The output is deterministic and only the standard library is
used. The files are not committed: the tests write them into a temporary folder.
"""

import csv
import datetime as dt
import pathlib
import sys
from collections import defaultdict

import sim

HERE = pathlib.Path(__file__).parent
SEED, PAUSE = 44, 0.50
WS = sim.WARM_START


def day(d):
    return WS + dt.timedelta(days=d)


BRIEF = """\
# DAU drop in week 48

Daily active players (DAU) fell 8% week over week: the dashboard shows the week of 2026-11-23 to \
2026-11-29 against the week of 2026-11-16 to 2026-11-22. iOS looks worst. We think the new \
tutorial that shipped in iOS 3.4 caused it: players hit it on first launch and leave. D1 \
retention also looks down. What moved, is it real, and what should we check next?
"""
HEADER = """\
metric: Daily active players
definition: distinct players with at least one session on a UTC calendar day, per day; \
weekly figure is the mean of the seven daily values
current: 2026-11-23..2026-11-29
base: 2026-11-16..2026-11-22
basis: week_over_week
aggregation: mean
as_of: 2026-12-01
time_zone: UTC
retention.metric: D1 retention of installs
retention.kind: on
retention.return_event: any session
retention.anchor_event: install
retention.denominator: all_installs
retention.window_model: calendar
retention.lag_days: 0
retention.ages: 1
players.active: at least one session on the UTC calendar day
players.first_seen: the UTC date of the first session
"""
CHANGELOG = [
    ("2026-09-17", "", "release", "platform=Android", "", "Android 3.1: new character skins"),
    ("2026-10-08", "", "release", "platform=iOS", "", "iOS 3.2: performance fixes"),
    ("2026-10-22", "2026-11-02", "campaign", "all", "", "Halloween event"),
    (
        "2026-11-17",
        "",
        "release",
        "platform=Android",
        "",
        "Android 3.5: seasonal event and store listing refresh",
    ),
    ("2026-11-19", "", "release", "platform=iOS", "", "iOS 3.4: new tutorial and SDK update"),
    ("2026-11-26", "", "holiday", "all", "", "US Thanksgiving"),
]


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main(out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    s = sim.simulate(SEED, PAUSE)
    players, act = s["players"], s["activity"]
    off = (sim.H0 - WS).days
    cell = defaultdict(int)
    for (_pid, _inst, p, c, _ci), a in zip(players, act, strict=True):
        for d in a:
            if d >= off:
                cell[(d, p, c)] += 1
    rows = []
    for i in range(98):
        d = off + i
        for p in sim.PLATFORMS:
            for c in ("US", "ROW"):
                rows.append((day(d).isoformat(), p, c, cell[(d, p, c)]))
        rows.append(
            (
                day(d).isoformat(),
                "(total)",
                "(total)",
                sum(cell[(d, p, c)] for p in sim.PLATFORMS for c in ("US", "ROW")),
            )
        )
    write_csv(out / "breakdown.csv", ("period", "platform", "country", "value"), rows)
    # retention, long form: install-day cohorts of 2026-11-16..2026-11-29 at ages 1 and 7
    # (a cell is blank until it is observable at as_of 2026-12-01)
    installs = defaultdict(int)
    ret = defaultdict(int)
    w47 = (dt.date(2026, 11, 16) - WS).days
    last_complete = (dt.date(2026, 11, 30) - WS).days
    for (_pid, inst, p, _c, _ci), a in zip(players, act, strict=True):
        if w47 <= inst < w47 + 14:
            installs[(inst, p)] += 1
            aset = set(a)
            for age in (1, 7):
                if inst + age <= last_complete and (inst + age) in aset:
                    ret[(inst, p, age)] += 1
    rrows = []
    for inst in range(w47, w47 + 14):
        for age in (1, 7):
            obs = inst + age <= last_complete
            tn = tx = 0
            for p in sim.PLATFORMS:
                n = installs[(inst, p)]
                rrows.append(
                    (
                        day(inst).isoformat(),
                        day(inst).isoformat(),
                        age,
                        "day",
                        n,
                        ret[(inst, p, age)] if obs else "",
                        p,
                    )
                )
                tn += n
                tx += ret[(inst, p, age)] if obs else 0
            rrows.append(
                (
                    day(inst).isoformat(),
                    day(inst).isoformat(),
                    age,
                    "day",
                    tn,
                    tx if obs else "",
                    "all",
                )
            )
    write_csv(
        out / "retention.csv",
        ("cohort_start", "cohort_end", "age", "age_unit", "cohort_size", "retained", "platform"),
        rrows,
    )
    write_csv(
        out / "changelog.csv", ("start", "end", "kind", "scope", "rollout_share", "text"), CHANGELOG
    )
    prow = []
    for (pid, inst, _p, _c, _ci), a in zip(players, act, strict=True):
        for d in a:
            if w47 - 7 <= d < w47 + 14:
                prow.append((f"P{pid:06d}", day(d).isoformat(), day(inst).isoformat()))
    prow.sort(key=lambda r: (r[1], r[0]))
    write_csv(out / "players.csv", ("player_id", "date", "first_seen"), prow)
    (out / "header.md").write_text(HEADER)
    (out / "brief.md").write_text(BRIEF)
    print(
        f"breakdown rows {len(rows)} retention rows {len(rrows)} player-days {len(prow)} -> {out}"
    )


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "data")
