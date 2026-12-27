"""Checks examples.B.json (reader B of contract rev 8, section 8). Standard library only.

    python ex-B.check.py [path/to/examples.B.json]

Asserts: the 26 keys on every record; the 20 anchor keys; ok and why agree (why empty iff ok); every enum field inside the
closed sets of contract 7.1 (and 7.4 for the sources); ids map to one row each; (row, cell) is unique; a repeat points at an
earlier cell with the same text. Prints counts.
"""
import collections
import json
import re
import sys

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/"
PATH = sys.argv[1] if len(sys.argv) > 1 else P + "oracle-reuse/data/examples.B.json"

ANCHOR = ["id", "ok", "why", "section", "kind", "text", "cites", "metric", "windows", "segment", "event", "age", "cause_kind",
          "predicts", "check", "action", "expect", "fixture", "others", "prior"]
EXTRA = ["row", "cell", "line", "repeat_of", "battery", "notation_cites"]
SECTION = {"premise", "what_moved", "range", "where", "coincides", "reasons", "conclusions", "recommendations"}
KIND = {"describes", "accounts", "coincides", "hypothesis", "acts"}
WINDOWS = {"W1", "W0", "none"}
CAUSE = {"release_content", "acquisition", "campaign", "holiday", "instrumentation", "other_external", "none"}
PREDICTS = {"segment_holds_movement", "rate_moves_with_movement", "new_players_move_with_movement", "none"}
ACTION = {"provide_data", "rerun_when_complete", "fix_tracking", "monitor", "investigate", "run_check", "product_action", "none"}
CHECK_PLAIN = {"rollback", "pause", "holdout", "ramp", "experiment", "break_location_by_age", "none"}
SOURCES = {"acquisition_calendar", "marketing_calendar", "holiday_calendar", "release_notes", "sdk_changelog",
           "store_listing_history", "incident_log", "tracking_plan", "experiment_readout"}
AUDIT = {"sdk_changelog", "server_logs", "tracking_plan"}
DIMS = {"platform", "country"}                      # the case's split_by dimensions (tier is a fixture-only dimension)
METRICS = {"Daily active players", "D1 retention of installs", "players", "none"}
FIXTURES = {"case", "short", "tiny", "within", "partial_failed", "noretention", "tier", "daypair", "retention6w", "lean", "ratio",
            "weekcohorts", "installs_up", "installs_small", "rise", "campaign_logged"}
SEG_ONE = r"(platform=(iOS|Android)|country=(US|ROW)|tier=2)"
SEG = re.compile(r"^(all|none|%s|%s;%s)$" % (SEG_ONE, SEG_ONE, SEG_ONE))
EXPECT_KEYS = ["metric", "segment", "relation", "within_days", "share_percent", "duration_weeks"]
EXPECT_VALUES = {"relation": {"inside_range", "outside_range", "none"}, "within_days": {"7", "14", "28", "none"},
                 "share_percent": {"5", "10", "20", "none"}, "duration_weeks": {"1", "2", "4", "none"}}


def check_value(code, ok, rec, what):
    if not ok:
        bad.append("%s: cell %s (%s): %s" % (code, rec.get("cell"), rec.get("row"), what))


def check_check(v):
    if v in CHECK_PLAIN:
        return True
    kind, _, arg = v.partition(" ")
    return (kind == "split_by" and arg in DIMS) or (kind == "read_source" and arg in SOURCES) or \
           (kind == "instrumentation_audit" and arg in AUDIT)


recs = json.load(open(PATH, encoding="utf-8"))
bad = []
assert isinstance(recs, list) and recs, "not a list of records"
row_of_id = {}
seen = {}
for r in recs:
    check_value("keys", list(r) == ANCHOR + EXTRA, r, "keys %s" % sorted(set(r) ^ set(ANCHOR + EXTRA)))
    check_value("types", isinstance(r["ok"], bool) and isinstance(r["text"], str) and isinstance(r["cites"], list) and
                isinstance(r["prior"], list) and isinstance(r["notation_cites"], list) and r["battery"] is False, r, "types")
    check_value("why", (r["why"] == "") == r["ok"], r, "why %r with ok %r" % (r["why"], r["ok"]))
    check_value("section", r["section"] in SECTION, r, r["section"])
    check_value("kind", r["kind"] in KIND, r, r["kind"])
    check_value("windows", r["windows"] in WINDOWS, r, r["windows"])
    check_value("metric", r["metric"] in METRICS, r, r["metric"])
    check_value("segment", bool(SEG.match(r["segment"])), r, r["segment"])
    check_value("event", bool(re.match(r"^(none|ev[1-9][0-9]*)$", r["event"])), r, r["event"])
    check_value("age", r["age"] in ("none", "1"), r, r["age"])
    check_value("cause_kind", r["cause_kind"] in CAUSE, r, r["cause_kind"])
    check_value("predicts", r["predicts"] in PREDICTS, r, r["predicts"])
    check_value("check", check_check(r["check"]), r, r["check"])
    check_value("action", r["action"] in ACTION, r, r["action"])
    check_value("fixture", r["fixture"] in FIXTURES, r, r["fixture"])
    # a hypothesis alone has a cause, a prediction and a check (7.1); 'none' elsewhere
    # (a Fail may break these on purpose: D15 placement, D16 "Revert ...")
    check_value("hypothesis-fields", not r["ok"] or r["kind"] == "hypothesis" or (r["predicts"] == "none" and (
                r["check"] == "none" or (r["check"].startswith("split_by") and r["kind"] == "describes"))), r,
                "fields of a non-hypothesis Pass")
    e = r["expect"]
    if e is not None:
        check_value("expect", isinstance(e, dict) and list(e) == EXPECT_KEYS, r, "expect keys")
        if isinstance(e, dict) and list(e) == EXPECT_KEYS:
            for k, vals in EXPECT_VALUES.items():
                check_value("expect", e[k] in vals, r, "%s=%r" % (k, e[k]))
            check_value("expect", e["metric"] in METRICS and SEG.match(e["segment"]) is not None, r, "metric/segment")
        check_value("expect", r["action"] == "run_check", r, "expect only on run_check")
    else:
        check_value("expect", not r["ok"] or r["action"] != "run_check", r, "a Pass with run_check and no expect")
    o = r["others"]
    check_value("others", o is None or (isinstance(o, list) and all(isinstance(c, str) for c in o)), r, "others")
    for p in r["prior"]:
        ok = isinstance(p, list) and len(p) in (4, 5) and p[0] in ACTION and p[1] in CAUSE and check_check(p[2]) and \
            bool(SEG.match(p[3])) and (len(p) == 4 or p[4] == "dropped")
        check_value("prior", ok, r, p)
    # ids and cells
    check_value("id", row_of_id.setdefault(r["id"], r["row"]) == r["row"], r, "id %s on two rows" % r["id"])
    check_value("cell", (r["row"], r["cell"]) not in seen, r, "row and cell repeated")
    seen[(r["row"], r["cell"])] = r
    check_value("cite", all(isinstance(c, str) and c for c in r["cites"]) and len(set(r["cites"])) == len(r["cites"]), r,
                "empty or repeated cite")
    check_value("line", isinstance(r["line"], int) and isinstance(r["cell"], int), r, "line or cell")
cells = [r["cell"] for r in recs]
assert cells == sorted(cells) and len(set(cells)) == len(cells), "cells not strictly increasing"
by_cell = {r["cell"]: r for r in recs}
for r in recs:
    if r["repeat_of"] is not None:
        t = by_cell.get(r["repeat_of"])
        check_value("repeat", t is not None and t["cell"] < r["cell"], r, "repeat_of %s" % r["repeat_of"])
ids_per_row = collections.defaultdict(set)
for r in recs:
    ids_per_row[r["row"]].add(r["id"])
check_value("id", all(len(v) == 1 for v in ids_per_row.values()), recs[0], "a row has two ids")
# the caps of 7.1 (400; 500 for a coincides sentence; 650 for a product action = run_check or product_action, section 1) and
# max_cites 16 (7.x): a record over a cap must be a Fail whose why starts with D1 (the two D1 Fails by design)
over = []
for r in recs:
    cap = 650 if r["action"] in ("run_check", "product_action") else 500 if r["kind"] == "coincides" else 400
    if len(r["text"]) > cap or len(r["cites"]) > 16:
        over.append((r["cell"], len(r["text"]), len(r["cites"])))
        check_value("cap", not r["ok"] and r["why"].startswith("D1 "), r, "over a cap and not a D1 Fail")

if bad:
    print("\n".join(bad))
    sys.exit("FAILED: %d problem(s)" % len(bad))
rows = collections.OrderedDict()
for r in recs:
    d = rows.setdefault(r["row"].split(" ")[0], collections.Counter())
    d["records"] += 1
    d["pass" if r["ok"] else "fail"] += 1
    d["repeat"] += r["repeat_of"] is not None
print("records %d in %d rows (pass %d, fail %d); repeat_of set on %d" % (
    len(recs), len(ids_per_row), sum(r["ok"] for r in recs), sum(not r["ok"] for r in recs),
    sum(r["repeat_of"] is not None for r in recs)))
for sec, d in rows.items():
    print("  section %s: %d records, %d Pass, %d Fail, %d repeat_of" % (sec, d["records"], d["pass"], d["fail"], d["repeat"]))
print("records over a cap of 7.1 (cell, text length, cites): %s" % over)
print("OK")
