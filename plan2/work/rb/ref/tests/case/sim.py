"""Agent-based generator for the worked example (synthetic mobile game "Tiny Kingdoms").

Standard library only. Run with: python3 -B sim.py [seed]
(writes nothing; imported by make_files.py and gen_retention.py)

Hidden truth (the tool is never told it):
  * 2026-11-23 (Mon): iOS paid user acquisition is paused. iOS installs drop to half of normal
    (`pause` = 0.50, the default). This is NOT in the change log. It is the whole fall.
  * 2026-11-19 (Thu): iOS 3.4 ships a new tutorial. True effect: iOS D1 retention of installs from
    that day on is multiplied by 1.05 (a small improvement). The brief blames this release.
  * 2026-11-17 (Tue): Android 3.5 ships a seasonal event. True effect: Android activity x1.008 and
    Android D1 of installs from that day on x1.03. Unrelated to the fall.
  * 2026-11-26 (Thu): US Thanksgiving. No effect is simulated.
"""

from __future__ import annotations

import datetime as dt
import math
import random

WARM_START = dt.date(2026, 4, 26)  # 120 days before the history starts
H0 = dt.date(2026, 8, 24)  # history starts (Monday)
H1 = dt.date(2026, 11, 29)  # history ends (Sunday), 98 days
LAST = dt.date(2026, 11, 30)  # last day with player activity in the export

UA_PAUSE = dt.date(2026, 11, 23)
TUTORIAL = dt.date(2026, 11, 19)
ANDROID_REL = dt.date(2026, 11, 17)
# iOS 3.4 tutorial: D1 retention of installs from 2026-11-19 on (true effect, small, positive)
TUTORIAL_D1 = 1.05
# Android 3.5 seasonal event: D1 of installs from 2026-11-17 on (small, positive)
ANDROID_D1 = 1.03
# Scenario knob: iOS activity factor for ages >= 1 from BUG_DATE (a release that breaks iOS);
# 1.0 = no effect
BUG_FACTOR = 1.0
BUG_DATE = dt.date(2026, 11, 19)

PLATFORMS = ("iOS", "Android")
CLASSES = (("casual", 0.60, 0.30), ("regular", 0.30, 0.60), ("core", 0.10, 0.95))
G = {"iOS": 0.94, "Android": 0.58}  # platform factor on activity
INSTALLS = {"iOS": 520.0, "Android": 320.0}
US_SHARE = {"iOS": 0.62, "Android": 0.24}
DOW = (0.975, 0.97, 0.975, 0.98, 1.02, 1.04, 1.04)  # Mon..Sun
INSTALL_DOW = (0.97, 0.97, 0.98, 0.99, 1.02, 1.04, 1.03)
WEEKLY_TREND = 0.0025


def _h(age: int) -> float:
    return age**-0.55 * math.exp(-age / 120.0)


def simulate(seed: int, pause: float = 0.50):
    rnd = random.Random(seed)
    days = (LAST - WARM_START).days + 1
    # exogenous shocks: UA volume wanders slowly, activity has a shared daily shock
    ua = {p: 0.0 for p in PLATFORMS}
    shock = 0.0
    players = []  # (id, install_idx, platform, country, class_idx)
    ua_path = {p: [] for p in PLATFORMS}
    shock_path = []
    next_id = 1
    installs_by_day = {p: [0] * days for p in PLATFORMS}
    for d in range(days):
        date = WARM_START + dt.timedelta(days=d)
        shock = 0.5 * shock + rnd.gauss(0, 0.013)
        shock_path.append(shock)
        weeks = d / 7.0
        for p in PLATFORMS:
            ua[p] = 0.85 * ua[p] + rnd.gauss(0, 0.028)
            ua_path[p].append(ua[p])
            lam = INSTALLS[p] * math.exp(WEEKLY_TREND * weeks + ua[p]) * INSTALL_DOW[date.weekday()]
            if p == "iOS" and date >= UA_PAUSE:
                lam *= pause
            n = max(0, round(rnd.gauss(lam, math.sqrt(lam))))
            installs_by_day[p][d] = n
            for _ in range(n):
                country = "US" if rnd.random() < US_SHARE[p] else "ROW"
                r = rnd.random()
                acc = 0.0
                cls = len(CLASSES) - 1
                for i, (_, share, _) in enumerate(CLASSES):
                    acc += share
                    if r < acc:
                        cls = i
                        break
                players.append((next_id, d, p, country, cls))
                next_id += 1
    # activity: returns active[player_index] = set of day indexes
    base = {}
    for p in PLATFORMS:
        for ci, (_, _, s) in enumerate(CLASSES):
            base[(p, ci)] = [0.0] + [G[p] * s * _h(a) for a in range(1, days + 1)]
    activity = [[] for _ in players]
    daily_active = {p: [0] * days for p in PLATFORMS}
    for d in range(days):
        date = WARM_START + dt.timedelta(days=d)
        dow = DOW[date.weekday()]
        mult = {}
        for p in PLATFORMS:
            m = dow * math.exp(shock_path[d])
            if p == "Android" and date >= ANDROID_REL:
                m *= 1.008
            mult[p] = m
        for idx, (_pid, inst, p, _country, ci) in enumerate(players):
            if inst > d:
                continue
            age = d - inst
            if age == 0:
                active = True
            else:
                pr = base[(p, ci)][age] * mult[p]
                if p == "iOS" and date >= BUG_DATE:
                    pr *= BUG_FACTOR
                if age == 1 and p == "iOS" and (WARM_START + dt.timedelta(days=inst)) >= TUTORIAL:
                    pr *= TUTORIAL_D1
                if (
                    age == 1
                    and p == "Android"
                    and (WARM_START + dt.timedelta(days=inst)) >= ANDROID_REL
                ):
                    pr *= ANDROID_D1
                active = rnd.random() < min(0.97, pr)
            if active:
                activity[idx].append(d)
                daily_active[p][d] += 1
    return {
        "players": players,
        "activity": activity,
        "daily_active": daily_active,
        "installs_by_day": installs_by_day,
        "days": days,
    }


if __name__ == "__main__":
    import sys

    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    sim = simulate(seed)
    off = (H0 - WARM_START).days
    tot = [
        sim["daily_active"]["iOS"][off + i] + sim["daily_active"]["Android"][off + i]
        for i in range(98)
    ]
    wk = [sum(tot[7 * k : 7 * k + 7]) for k in range(14)]
    ch = [wk[k] / wk[k - 1] - 1 for k in range(1, 14)]
    print("seed", seed, "weekly sums", wk)
    print("WoW changes", [f"{c * 100:+.2f}" for c in ch])
    ios = [sum(sim["daily_active"]["iOS"][off + 7 * k : off + 7 * k + 7]) for k in range(14)]
    andr = [sum(sim["daily_active"]["Android"][off + 7 * k : off + 7 * k + 7]) for k in range(14)]
    print("iOS last two weeks", ios[-2:], f"{(ios[-1] / ios[-2] - 1) * 100:+.2f}")
    print("Android last two weeks", andr[-2:], f"{(andr[-1] / andr[-2] - 1) * 100:+.2f}")
