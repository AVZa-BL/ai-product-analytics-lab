#!/usr/bin/env python3
"""ex-A check (stdlib only): loads oracle-reuse/data/examples.A.json and asserts its shape; prints the counts.

Closed sets are those of contract 7.1 (and 9.1, 9.2, 7.4); the fixtures are those of the table of contract section 1.
Usage: python3 ex-A.check.py [path-to-json]
"""
import collections
import json
import re
import sys

G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
PATH = sys.argv[1] if len(sys.argv) > 1 else G + "/oracle-reuse/data/examples.A.json"

ANCHOR = ["id", "ok", "why", "section", "kind", "text", "cites", "metric", "windows", "segment", "event", "age", "cause_kind",
          "predicts", "check", "action", "expect", "fixture", "others", "prior"]
EXTRA = ["row", "cell", "line", "repeat_of", "battery", "notation_cites"]

SECTIONS = {"premise", "what_moved", "range", "where", "coincides", "reasons", "conclusions", "recommendations"}      # 7.2
KINDS = {"describes", "accounts", "coincides", "hypothesis", "acts"}                                              # 7.1
WINDOWS = {"W1", "W0", "none"}                                                                                   # 7.1
EVENTS = {"none"} | {f"ev{i}" for i in range(1, 8)}                                                              # 7.1 (the case logs 6 events, 7 with the pause)
AGES = {"none", "1", "7", "30"}                                                                                  # 7.1: the declared ages (2.2 default 1, 7, 30)
CAUSE_KINDS = {"none", "release_content", "acquisition", "campaign", "holiday", "instrumentation", "other_external"}  # 9.1
PREDICTS = {"none", "segment_holds_movement", "rate_moves_with_movement", "new_players_move_with_movement"}      # 9.2
READ_SOURCES = {"acquisition_calendar", "marketing_calendar", "holiday_calendar", "release_notes", "sdk_changelog",
                "store_listing_history", "incident_log", "tracking_plan", "experiment_readout"}                  # 7.4
AUDIT_SOURCES = {"sdk_changelog", "server_logs", "tracking_plan"}                                                # 7.4
PLAIN_CHECKS = {"none", "rollback", "pause", "holdout", "ramp", "experiment", "break_location_by_age"}           # 7.1
DIMENSIONS = {"platform", "country", "tier"}                                                                     # the case's columns and the `tier` fixture
ACTIONS = {"none", "provide_data", "rerun_when_complete", "fix_tracking", "monitor", "investigate", "run_check", "product_action"}  # 9.3
EXPECT_KEYS = ["metric", "segment", "relation", "within_days", "share_percent", "duration_weeks"]
EXPECT_VALUES = {"relation": {"inside_range", "outside_range", "none", "?"}, "within_days": {"7", "14", "28", "none"},
                 "share_percent": {"5", "10", "20", "none"}, "duration_weeks": {"1", "2", "4", "none"}}          # 7.1, 7.4
FIXTURES = {"case", "short", "tiny", "within", "partial_failed", "noretention", "tier", "daypair", "retention6w", "lean", "ratio",
            "weekcohorts", "installs_up", "installs_small", "rise", "campaign_logged"}                           # contract section 1
METRICS = {"Daily active players", "D1 retention of installs", "?", "none"}                                      # header, retention.metric; `?` = the players' metric, whose name the contract does not give (7.1, line 321)
FAMILIES = {"parameters", "window", "check", "movement", "split", "funnel", "range", "looks", "premise", "event", "relation",
            "candidates", "coverage", "lifecycle", "retention", "installs", "contrast", "gate"}                  # 3.3
SEG_RE = re.compile(r"^(all|none|(%s)=[^;=]+(;(%s)=[^;=]+)?)$" % ("|".join(DIMENSIONS), "|".join(DIMENSIONS)))
CITE_RE = re.compile(r"^(?P<fam>[a-z]+)\.(?P<stat>\(all\)|[A-Za-z0-9_]+)(\((?P<args>[^()]*)\))?(\[(D\d+|players)\])?$")
BRIEF_RE = re.compile(r"^brief paragraph \d+$")


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def check_check(value):
    if value in PLAIN_CHECKS:
        return True
    m = re.fullmatch(r"(split_by|instrumentation_audit|read_source) (\S+)", value)
    if not m:
        return False
    kind, arg = m.groups()
    return (kind == "split_by" and arg in DIMENSIONS) or (kind == "instrumentation_audit" and arg in AUDIT_SOURCES) or (
        kind == "read_source" and arg in READ_SOURCES)


def main():
    data = json.load(open(PATH, encoding="utf-8"))
    if not isinstance(data, list) or not data:
        fail("not a non-empty JSON list")
    per_row_ids = collections.defaultdict(set)
    seen_cells = set()
    last_cell = 0
    nrow = collections.OrderedDict()
    for i, r in enumerate(data):
        where = f"record {i} (cell {r.get('cell')})"
        if list(r) != ANCHOR + EXTRA:
            miss = [k for k in ANCHOR + EXTRA if k not in r]
            extra = [k for k in r if k not in ANCHOR + EXTRA]
            fail(f"{where}: keys differ (missing {miss}, extra {extra}, or order)")
        # id, row, cell
        per_row_ids[r["row"]].add(r["id"])
        if len(per_row_ids[r["row"]]) != 1:
            fail(f"{where}: row {r['row']!r} carries several ids {per_row_ids[r['row']]}")
        if (r["row"], r["cell"]) in seen_cells:
            fail(f"{where}: duplicate (row, cell)")
        seen_cells.add((r["row"], r["cell"]))
        if not isinstance(r["cell"], int) or r["cell"] <= last_cell:
            fail(f"{where}: cell numbers must increase in document order")
        last_cell = r["cell"]
        if not isinstance(r["line"], int):
            fail(f"{where}: line")
        # ok / why
        if not isinstance(r["ok"], bool):
            fail(f"{where}: ok is not a bool")
        if (r["why"] == "") != r["ok"]:
            fail(f"{where}: why must be empty iff ok (ok={r['ok']}, why={r['why']!r})")
        if not r["ok"] and not re.match(r"^D\d+ ", r["why"]):
            fail(f"{where}: a Fail's why starts with the problem code D<n> then the reason: {r['why']!r}")
        # enums
        for key, allowed in (("section", SECTIONS), ("kind", KINDS), ("windows", WINDOWS), ("event", EVENTS), ("age", AGES),
                             ("cause_kind", CAUSE_KINDS), ("predicts", PREDICTS), ("action", ACTIONS), ("fixture", FIXTURES),
                             ("metric", METRICS)):
            if r[key] not in allowed:
                fail(f"{where}: {key}={r[key]!r} outside its closed set")
        if not SEG_RE.match(r["segment"]):
            fail(f"{where}: segment {r['segment']!r}")
        if not check_check(r["check"]):
            fail(f"{where}: check {r['check']!r}")
        if r["battery"] is not False:
            fail(f"{where}: battery must be false in this export")
        # expect
        if r["expect"] is not None:
            e = r["expect"]
            if list(e) != EXPECT_KEYS:
                fail(f"{where}: expect keys {list(e)}")
            if e["metric"] not in METRICS - {"none"} or not SEG_RE.match(e["segment"]):
                fail(f"{where}: expect metric/segment")
            for k, allowed in EXPECT_VALUES.items():
                if e[k] not in allowed:
                    fail(f"{where}: expect.{k}={e[k]!r}")
            if r["action"] != "run_check":
                fail(f"{where}: expect only for run_check (7.1)")
        # others
        if r["others"] is not None and not (isinstance(r["others"], list) and all(isinstance(x, str) for x in r["others"])):
            fail(f"{where}: others")
        # prior: a list of earlier sentences [action, cause_kind, check, segment(, "dropped")]
        if not isinstance(r["prior"], list):
            fail(f"{where}: prior is not a list")
        for p in r["prior"]:
            if not (isinstance(p, list) and len(p) in (4, 5) and all(isinstance(x, str) for x in p)):
                fail(f"{where}: prior entry {p!r}")
            if p[0] not in ACTIONS or p[1] not in CAUSE_KINDS or not check_check(p[2]) or not SEG_RE.match(p[3]):
                fail(f"{where}: prior entry values {p!r}")
            if len(p) == 5 and p[4] != "dropped":
                fail(f"{where}: prior mark {p[4]!r}")
        # cites and notation_cites
        for key in ("cites", "notation_cites"):
            if not isinstance(r[key], list) or not all(isinstance(x, str) for x in r[key]):
                fail(f"{where}: {key} is not a list of strings")
        if len(set(r["cites"])) != len(r["cites"]):
            fail(f"{where}: a cite is repeated")
        for c in r["cites"]:
            if BRIEF_RE.match(c):
                continue
            m = CITE_RE.match(c)
            if not m or m["fam"] not in FAMILIES:
                fail(f"{where}: cite {c!r} is not `family.stat[(segment, event)][[D1] or [players]]`")
        if not isinstance(r["text"], str) or not r["text"]:
            fail(f"{where}: text")
        if r["repeat_of"] is not None and not (isinstance(r["repeat_of"], int) and r["repeat_of"] < r["cell"]):
            fail(f"{where}: repeat_of")
        nrow[r["row"]] = nrow.get(r["row"], 0) + 1
    cells = {r["cell"]: r for r in data}
    for r in data:
        if r["repeat_of"] is not None:
            base = cells.get(r["repeat_of"])
            if base is None or base["text"] != r["text"]:
                fail(f"cell {r['cell']}: repeat_of {r['repeat_of']} does not hold the same text")
    # the four anchor records (the old export's first four, in notation)
    anchor_text = "Daily active players changed by -7.99% week over week."
    base = dict(section="what_moved", kind="describes", metric="Daily active players", windows="W1", segment="all", event="none",
                age="none", cause_kind="none", predicts="none", check="none", action="none", expect=None, fixture="case", prior=[])
    exp = [
        dict(base, id="D1", ok=True, why="", text=anchor_text, cites=["movement.change_pct"], others=None),
        dict(base, id="D1", ok=False, why="D1 cites nothing", text=anchor_text, cites=[], others=None),
        dict(base, id="D1", ok=False, why="D1 text over the cap", text=" ".join([anchor_text] * 8), cites=["movement.change_pct"], others=None),
        dict(base, id="D1c", ok=True, why="", section="conclusions", text=anchor_text, cites=["movement.change_pct"],
             others=["movement.change_pct"]),
    ]
    if len(exp[2]["text"]) != 439:
        fail("anchor 3 text is not 439 characters")
    for k, e in enumerate(exp):
        for key, want in e.items():
            if data[k][key] != want:
                fail(f"anchor record {k + 1}: {key} = {data[k][key]!r}, expected {want!r}")
    # counts
    by_sec = collections.OrderedDict()
    for r in data:
        s = r["row"].split()[0]
        d = by_sec.setdefault(s, collections.Counter())
        d["records"] += 1
        d["pass" if r["ok"] else "fail"] += 1
        d["repeats"] += r["repeat_of"] is not None
    print("OK:", PATH)
    print("records:", len(data), "| rows:", len(nrow), "| pass:", sum(r["ok"] for r in data), "| fail:", sum(not r["ok"] for r in data),
          "| repeats:", sum(r["repeat_of"] is not None for r in data), "| cells", data[0]["cell"], "to", data[-1]["cell"])
    for s, d in by_sec.items():
        print(f"  {s}: rows {sum(1 for x in nrow if x.startswith(s))}, records {d['records']} (pass {d['pass']}, fail {d['fail']}, repeats {d['repeats']})")
    print("  events cited by a record's `event` field:", sorted({r["event"] for r in data} - {"none"}))
    print("  fixtures used:", sorted({r["fixture"] for r in data}))
    print("  fields the contract does not state, written `?`:", sum(1 for r in data if r["metric"] == "?"), "metric,",
          sum(1 for r in data if r["expect"] and r["expect"]["relation"] == "?"), "expect.relation")
    print("  run_check records with expect:", sum(1 for r in data if r["expect"] is not None), "| records with a prior:", sum(1 for r in data if r["prior"]))


if __name__ == "__main__":
    main()
