"""Write oracle-reuse/data/fixtures.json from the contract's section 1 table (read from the file) and the
machine form of each ledger recipe (locations written by the built locations.make).

Run with the ref venv python.  Everything stated in a 'contract' field was read from the contract file;
everything under 'real_run_t17' was run (see ledger_probe.json, recipes_run.json in work-fixtures).
"""
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
G = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground")
CONTRACT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md")
sys.path.insert(0, str(G / "ref" / "analyst-iv-diagnose" / "src"))
from analyst_iv_diagnose.locations import make, parse  # noqa: E402

M = "Daily active players"
case = json.load(open(G / "oracle-reuse" / "data" / "case_ledger.json"))
t17 = {e["location"]: e for e in case["entries"]}
lines = CONTRACT.read_text().split("\n")

# --- the table, as written (contract lines 15 to 28) ---
table = {}
for no in range(15, 29):
    cells = [c.strip() for c in lines[no - 1].strip().strip("|").split(" | ")]
    assert len(cells) == 4, (no, cells)
    for name in re.findall(r"`([a-z0-9_]+)`", cells[0]):
        table[name] = {"line": no, "kind": cells[1], "recipe": cells[2], "families": [f.strip("` ") for f in cells[3].split(",")]}
assert len(table) == 15, len(table)


def loc(kind, **k):
    s = make(kind, **k)
    assert parse(s)
    return s


def rng(stat, win="W1"):
    return loc("range", metric=M, win=win, seg="all", stat=stat)


def inst(stat, seg="platform=iOS"):
    return loc("installs", win="W1", seg=seg, stat=stat) if seg == "all" else loc("installs", win="W1", dim="platform", seg=seg, stat=stat)


def chk(name, stat):
    return loc("check", name=name, stat=stat)


def op(location, notation, value, cls, line, precision, note=""):
    return {
        "location": location,
        "notation": notation,
        "field": "text",
        "value": value,
        "class": cls,
        "contract_line": line,
        "precision": precision,
        "case_entry_at_t17": ({"id": t17[location]["id"], "text": t17[location]["text"]} if location in t17 else None),
        "note": note,
    }


def rm(location, notation, line, precision, note=""):
    d = op(location, notation, None, None, line, precision, note)
    d.pop("value"); d.pop("field"); d.pop("class")
    return d


EVENTS = ["ev1", "ev2", "ev3", "ev4", "ev5", "ev6"]
ledger_ops = {
    "short": dict(
        puts=[op(rng("n"), "range.n (total, W1)", "4", "cnt", 15, "exact"),
              op(rng("p_min"), "range.p_min (total, W1)", "0.2000", "p4", 15, "exact")],
        removes=[],
        not_stated=["median, min, max, position, onset, onset_days, five_percent_n and every W0 entry: read as unchanged (the D8 Fail at line 433 quotes median 0.49 at n=4)",
                    "which window: 'the total' read as W1, the headline"],
    ),
    "tiny": dict(
        puts=[op(rng("n"), "range.n (total, W1)", "2", "cnt", 16, "exact"),
              op(rng("p_min"), "range.p_min (total, W1)", "0.3333", "p4", 16, "exact"),
              op(rng("position"), "range.position (total, W1)", "cannot_be_judged", "words", 16, "exact"),
              op(rng("onset"), "range.onset (total, W1)", "none", "words", 16, "exact")],
        removes=[],
        not_stated=["onset_days: the case holds 5; the contract (3.4) says onset_days is 1 to 13 and exists with an onset date; with onset none it should not exist: recipe silent",
                    "median, min, max, looks.k, and the relation and candidates entries (4.9 says the family exists only at beyond_all; D8 says 'below n_min: no onset, no relation'): recipe silent, families touched lists range only"],
    ),
    "within": dict(
        puts=[op(rng("position"), "range.position (total, W1)", "within", "words", 17, "exact")],
        removes=[],
        not_stated=["onset (2026-11-25) and onset_days (5): the recipe leaves them; 4.3 gives onset entries for beyond_all only; the real T17 code builds neither at within (run: current 2026-11-16..2026-11-22 against 2026-11-09..2026-11-15 gave position within and no onset entry)",
                    "relation, candidates: same remark as tiny"],
    ),
    "lean": dict(
        puts=[op(chk("parts_sum_to_total", "state"), "check.parts_sum_to_total", "not_checkable: <reason>; checkable with: <input>", "words", 23, "form_only",
                 "the contract gives the form (3.4) but no reason text for this check; the built T17 text on a breakdown without (total) rows is 'not_checkable: the breakdown has no (total) row; checkable with: a (total) row in the breakdown'"),
              op(chk("players_tie_out", "state"), "check.players_tie_out", "not_checkable: <reason>; checkable with: <input>", "words", 23, "form_only",
                 "the built T17 text is 'not_checkable: no players file was given; checkable with: a players file and a matching breakdown' (E57 on the T17 case, which has no players file)"),
              op(chk("(all)", "n_passed"), "check.(all).n_passed", "2", "cnt", 23, "inferred",
                 "from the case 4 passed (set B) minus the two; the real T17 run without (total) rows and without players gave n_passed 2, n_failed 0, n_not_checkable 5"),
              op(chk("(all)", "n_failed"), "check.(all).n_failed", "0", "cnt", 23, "inferred"),
              op(chk("(all)", "n_not_checkable"), "check.(all).n_not_checkable", "5", "cnt", 23, "inferred",
                 "read 'five checks in all' as five not_checkable (the case has 3: partial window, late-arriving data, definition or tracking change)")],
        removes=[],
        gate_effect="gate.unread of every event (6 in the case) gains the two names; the contract names the short names (section 6 table: 'parts sum to total', 'players tie-out') and does not give the order",
        not_stated=["the base ledger: the case with the full file set B (players file present), since lean says 'no players file' as a change", "gate.unread text and order"],
    ),
    "ratio": dict(
        puts=[op(loc("gate", ev=e, stat="state"), f"gate.state ({e})", "closed: relations are computed for additive headlines", "words", 24, "exact") for e in EVENTS],
        removes=[rm("relation|*", "every relation entry (W1)", 24, "exact", "pattern: every location of family relation"),
                 rm("candidates|*", "every candidates entry (W1)", 24, "exact", "pattern: every location of family candidates")],
        not_stated=["the base ledger: 'six-week table' read as file set C (retention6w); the headline would be the retention metric, 'D1 retention of installs': movement, split, funnel and range entries of a ratio headline are not part of the recipe",
                    "gate.rival and gate.unread of each event"],
    ),
    "weekcohorts": dict(
        puts=[],
        removes=[rm(inst(s, seg), f"installs.{s} ({seg})", 25, "exact", "all rows (all, iOS, Android): read from the family rule of 3.4 (day-grain cohorts only)")
                for seg in ("all", "platform=iOS", "platform=Android") for s in ("first_day_below_base", "days_below_base", "installs_onset")],
        not_stated=["installs_onset exists only with 7*k_weeks+14 = 42 days (3.4): the two-week case ledger holds none, so those three removes match nothing; a harness that raises on a remove matching nothing must tolerate them",
                    "relation.installs_lag (exists only with an installs_onset date): not mentioned"],
    ),
    "installs_up": dict(
        puts=[op(inst("change_pct"), "installs.change_pct (iOS)", "15.00", "pct2", 26, "exact", "contract writes +15.00%; pct2 text has no plus sign (case texts such as range.median 0.49)"),
              op(inst("first_day_below_base"), "installs.first_day_below_base (iOS)", "none", "words", 26, "exact"),
              op(inst("days_below_base"), "installs.days_below_base (iOS)", "0", "cnt", 26, "exact")],
        removes=[],
        not_stated=["installs.base and installs.current (iOS) are not changed (the case holds the base and current sums); the contract does not say whether they should follow change_pct",
                    "whether the iOS segment row carries dim=platform in its location (the grammar allows dim optional; the T17 split entries carry dim)"],
    ),
    "installs_small": dict(
        puts=[op(inst("change_pct"), "installs.change_pct (iOS)", "4.00", "pct2", 26, "exact", "contract writes +4.00% (under move_floor 10.0)"),
              op(inst("first_day_below_base"), "installs.first_day_below_base (iOS)", "none", "words", 26, "exact"),
              op(inst("days_below_base"), "installs.days_below_base (iOS)", "0", "cnt", 26, "exact")],
        removes=[],
        not_stated=["same as installs_up"],
    ),
    "rise": dict(
        puts=[op(loc("movement", metric=M, win="W1", seg="all", stat="change"), "movement.change", "454.3", "val", 27, "exact"),
              op(loc("movement", metric=M, win="W1", seg="all", stat="change_pct"), "movement.change_pct", "7.99", "pct2", 27, "exact"),
              op(inst("change_pct"), "installs.change_pct (iOS)", "49.40", "pct2", 27, "exact", "the case holds -49.40"),
              op(inst("first_day_above_base"), "installs.first_day_above_base (iOS)", "2026-11-23", "words", 27, "exact"),
              op(inst("days_above_base"), "installs.days_above_base (iOS)", "7", "cnt", 27, "exact")],
        removes=[rm(inst("first_day_below_base"), "installs.first_day_below_base (iOS)", 27, "exact", "'in place of the below entries': read for iOS only"),
                 rm(inst("days_below_base"), "installs.days_below_base (iOS)", 27, "exact")],
        not_stated=["movement.base and movement.current, the split entries and the range entries of a rising headline are not mentioned (read as unchanged)",
                    "whether the all and Android rows also take above entries in place of below ones (the family rule at 3.4 says every row does for a rising headline; the recipe prints the iOS figures only)"],
    ),
}

data_recipes = {
    "partial_failed": dict(
        flags_needed=["--header (data_through: 2026-11-29 14:00)", "--breakdown", "--brief", "--changelog", "--retention", "--players"],
        edit="header line `data_through: 2026-11-29 14:00` added (2.2: ISO timestamp in time_zone)",
        what="The header gives data_through 2026-11-29 14:00, so partial_window fails and the W1 entries of movement, split, range, relation, candidates, installs, retention and contrast are withheld.",
    ),
    "noretention": dict(
        flags_needed=["--header", "--breakdown", "--brief", "--changelog"],
        edit="no --retention and no --players flag",
        what="The run is given no retention table and no players file, so the retention metric, installs, contrast and lifecycle entries are absent, players_tie_out is not_checkable and looks reads m 4, k 2.",
    ),
    "tier": dict(
        flags_needed=["--header", "--breakdown (with a third dimension column tier)"],
        edit="a column `tier` whose value is the digit-only name 2 (contract line 20 gives no more)",
        what="The breakdown gets a third dimension tier with a segment whose name is the digits 2, so a digit-only segment value reaches the split entries and the figure rules.",
    ),
    "daypair": dict(
        flags_needed=["--header (basis: day_vs_week_earlier, no current/base keys) or --current/--base", "--current 2026-11-29", "--base 2026-11-22", "--breakdown", "--players"],
        edit="windows 2026-11-29 against 2026-11-22, basis day_vs_week_earlier; the case's players file",
        what="The windows are one day each (2026-11-29 against the same weekday a week earlier), so there is no onset or relation and the lifecycle entries read the players file for that day pair.",
    ),
    "retention6w": dict(
        flags_needed=["--header", "--breakdown", "--changelog", "--retention (retention6w.csv)"],
        edit="the retention file is retention6w.csv (gen_retention.py) in place of retention.csv",
        what="The retention table holds 42 cohort days at D1 only, so contrast (ev4, ev5), installs_onset, installs_lag and a range of the retention metric exist and looks reads m 10, k 5.",
    ),
    "campaign_logged": dict(
        flags_needed=["--header", "--breakdown", "--changelog (the 7-row log)", "--retention"],
        edit="row appended to changelog.csv: 2026-11-23,,campaign,platform=iOS,,iOS paid acquisition pause: iOS paid user acquisition paused",
        what="The change log holds a seventh event, ev7, the iOS paid acquisition pause on 2026-11-23, so n_on_onset_day reads 1, ev7 has a relation and a gate entry and the campaign gate clause applies.",
    ),
}

T17_FLAGS = ["--header", "--breakdown", "--current", "--base", "--no-model", "--out", "--force", "--help"]
records = []
records.append({
    "name": "case", "kind": "data", "is_case": True, "contract_line": 11,
    "recipe_text": "Tiny Kingdoms: sim.py seed 44, make_files.py, gen_retention.py (contract lines 9 to 11)",
    "families_touched": ["all"],
    "flags_needed": ["--header", "--brief", "--breakdown", "--retention", "--changelog", "--players"],
    "flags_present_at_T17": T17_FLAGS,
    "what_changes": "The base: the seven committed generator files (file set B uses header, brief, breakdown, retention, changelog, players); the ledger of the ledger recipes is the case ledger of set B.",
    "t17_ledger_entries": case["entries_total"], "t17_entries_by_family": case["entries_by_family"],
})
order = ["short", "tiny", "within", "partial_failed", "noretention", "tier", "daypair", "retention6w", "lean", "ratio", "weekcohorts", "installs_up", "installs_small", "rise", "campaign_logged"]
for n in order:
    t = table[n]
    if t["kind"] == "ledger":
        o = ledger_ops[n]
        records.append({
            "name": n, "kind": "ledger", "contract_line": t["line"], "recipe_text": t["recipe"], "families_touched": t["families"],
            "puts": o["puts"], "removes": o["removes"],
            **({"gate_effect": o["gate_effect"]} if "gate_effect" in o else {}),
            "not_stated_by_the_contract": o["not_stated"],
            "what_changes": {
                "short": "The total's history is cut to 4 earlier changes, so range.n reads 4 and p_min 0.2000 (the smallest p a check on 4 earlier changes can give).",
                "tiny": "The total's history is 2 earlier changes, so range.n is 2, p_min 0.3333, position cannot_be_judged and onset none.",
                "within": "The total's current change sits inside the earlier ones, so range.position reads within.",
                "lean": "The breakdown has no (total) row and there is no players file, so parts_sum_to_total and players_tie_out are not_checkable and five of the seven checks are not checkable.",
                "ratio": "The headline is the D1 retention (a ratio), so no relation or candidates entry exists and every event's gate.state reads closed: relations are computed for additive headlines.",
                "weekcohorts": "The cohorts are 7-day, so the daily installs timing entries (first_day_below_base, days_below_base, installs_onset) do not exist.",
                "installs_up": "iOS installs rose 15.00% (above move_floor) with no day below the base week.",
                "installs_small": "iOS installs rose 4.00% (under move_floor) with no day below the base week.",
                "rise": "The headline rose 454.3 (7.99%) and iOS installs rose 49.40%, with above-base entries in place of the below-base ones.",
            }[n],
            "flags_needed": "none (ledger recipe: overrides entries of the case ledger of set B)",
        })
    else:
        d = data_recipes[n]
        records.append({
            "name": n, "kind": "data", "contract_line": t["line"], "recipe_text": t["recipe"], "families_touched": t["families"],
            "flags_needed": d["flags_needed"], "flags_present_at_T17": T17_FLAGS,
            "runnable_at_T17": None,  # filled below from the run
            "file_edit": d["edit"], "what_changes": d["what"],
        })

# section-8 rows that use each fixture (from grep of the contract's rows; line numbers)
USES = {"short": [433], "tiny": [453, 462], "within": [453, 494], "partial_failed": [452], "noretention": [414, 463, 465], "tier": [383],
        "daypair": [443], "retention6w": [417, 464, 467], "lean": [464], "ratio": [461], "weekcohorts": [414], "installs_up": [465],
        "installs_small": [465], "rise": [414], "campaign_logged": [415, 419, 463, 466]}
for r in records:
    if r["name"] in USES:
        r["used_in_contract_lines"] = USES[r["name"]]

for r in records:
    if r["name"] == "tier":
        r["only_row_that_uses_it"] = "D2, digit-only names (contract line 383): 'Tier `2` fell 3.10%.' cites split.own_change_pct; the Fail 'Tier 2 fell 3.10%.' is refused as a bare figure"
        r["inferred_ledger_form"] = {
            "reading": "the row needs one split entry whose location holds the digit-only name 2 and whose own_change_pct is -3.10 (the sentence writes the magnitude after 'fell'); the contract gives no data that produces it (tier_probe.py: no natural grouping gives -3.10)",
            "puts": [op(loc("split", metric=M, win="W1", dim="tier", seg="tier=2", stat="own_change_pct"), "split.own_change_pct (tier=2)", "-3.10", "pct2", 383, "inferred")],
        }

run = json.load(open(G / "work-fixtures" / "recipes_run.json"))
probe = json.load(open(G / "work-fixtures" / "ledger_probe.json"))
status = {
    "partial_failed": "yes (header edit only): check partial_window 'failed: data_through 2026-11-29 14:00 is before the end of the last day 2026-11-29', W1 movement/range/split withheld; relation, candidates, installs, retention, contrast do not exist at T17",
    "noretention": "yes as T17 baseline: the T17 run reads neither file (no flag); entries 141 (T17 baseline); looks m 2 k 1 (contract: m 4 k 2 needs the relation and premise looks that T17 lacks)",
    "tier": "yes with a labelled assumption (one value, 2): 153 entries (24 more split entries); the tier=2 own_change_pct is -7.99, not -3.10",
    "daypair": "yes without --players (no flag at T17): window dates and W1 range change; lifecycle not computed (nothing computes it at T17)",
    "retention6w": "no: no --retention flag and no computation; the door reads the file and the ledger is unchanged",
    "campaign_logged": "no: no --changelog flag and no computation; the door reads the file and the ledger is unchanged",
}
for r in records:
    if r["name"] in status:
        r["runnable_at_T17"] = status[r["name"]]
for r in records:
    if r["name"] == "short":
        r["real_run_t17"] = {"how": "breakdown cut to the last 42 days", "range_W1": {k: v for k, v in probe["short = last 42 days (n 4)"]["range"].items() if k.startswith("W1")}}
    if r["name"] == "tiny":
        r["real_run_t17"] = {"how": "breakdown cut to the last 28 days", "range_W1": {k: v for k, v in probe["tiny = last 28 days (n 2)"]["range"].items() if k.startswith("W1")}, "looks": probe["tiny = last 28 days (n 2)"]["looks"]}
    if r["name"] == "lean":
        r["real_run_t17"] = {"how": "breakdown without the (total) rows (no players file as at T17)", "checks": {k: v for k, v in probe["lean = no (total) rows"]["checks"].items() if k in ("parts_sum_to_total.state", "players_tie_out.state", "(all).n_passed", "(all).n_failed", "(all).n_not_checkable")}}
    if r["name"] == "within":
        r["real_run_t17"] = {"how": "windows moved back a week (current 2026-11-16..2026-11-22)", "range_W1": {"current": "0.14", "n": "11", "p_min": "0.0833", "position": "within", "onset": "(no entry)", "onset_days": "(no entry)"}, "actions": ["provide_data", "monitor"]}

json.dump({"about": "one record per contract section 1 fixture (15) plus the case; puts/removes in machine form, locations written by locations.make of the built T17 package; 'precision' says how exactly the contract fixes a value (exact: written; inferred: derived by me; form_only: the contract gives a form but no text)",
           "contract": str(CONTRACT), "fixtures": records}, open(G / "oracle-reuse" / "data" / "fixtures.json", "w"), indent=1)
print(len(records), [r["name"] for r in records])
print(sum(len(r.get("puts", [])) for r in records), "puts;", sum(len(r.get("removes", [])) for r in records), "removes")
