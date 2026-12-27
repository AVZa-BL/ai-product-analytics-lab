"""ex-A: build examples.A.json from the printed items of contract section 8 (stdlib only).

Run: python3 build.py   (reads items.txt written by list.py; writes the export and notes.json)
"""
import copy, json, re, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-ex-A")
from lib import *  # noqa

OUT = G + "/oracle-reuse/data/examples.A.json"
CAUSES = {"release_content", "acquisition", "campaign", "holiday", "instrumentation", "other_external"}

# ---------------------------------------------------------------- read the printed items
ITEMS = {}      # item number -> dict(line, row, kind P/F, k, raw)
for ln in open(W + "/items.txt", encoding="utf-8").read().split("\n"):
    if not ln.strip():
        continue
    m = re.match(r"^\s*(\d+) L(\d+) (.*?) ([PF])(\d+): (.*)$", ln)
    n, line, row, pf, k, raw = int(m[1]), int(m[2]), m[3], m[4], int(m[5]), m[6]
    ITEMS[n] = dict(n=n, line=line, row=row, pf=pf, k=k, raw=raw)

TABLES = json.load(open(W + "/tables.json", encoding="utf-8"))
ROWSEC = {}      # line -> contract section
for t in TABLES:
    for r in t["rows"]:
        ROWSEC[r["line"]] = t["section"]

POINTERS = {6, 7, 65, 66, 77, 87, 102, 109, 111, 116, 149, 179, 182}   # cells that print only a pointer to another row
REPORT_TEXT = {132, 133}                                              # D17: a renderer test, no sentence
SKIP = POINTERS | REPORT_TEXT


def row_id(label, sec):
    if label == "D1 (conclusions)":
        return "D1c"
    m = re.search(r"\((D[\d, D]+)\)$", label)
    if sec == "8.4" and m:
        return "+".join(x.strip() for x in m.group(1).split(","))
    return re.match(r"D\d+", label).group(0)


# ---------------------------------------------------------------- record construction
def fresh(n):
    """a record whose fields come from the printed bracket"""
    it = ITEMS[n]
    raw = it["raw"]
    why = ""
    head = raw
    if it["pf"] == "F":
        head, why = raw.rsplit(" — ", 1)
    m = re.match(r"^“(.*)” \((.*)\)$", head, re.S)
    assert m, raw
    text, br = m.group(1), m.group(2)
    assert not br.startswith("as in"), raw
    rec, toks = parse_bracket_ext(br)
    rec.update(text=text, why=why, ok=(it["pf"] == "P"), ntoks=toks, rise=False, derived=False, others=None, expect=None)
    finish_cites(rec)
    rec["metric"] = metric_for(rec["cites"])
    rec["age"] = "1" if has_age(rec["ntoks"]) else "none"
    return rec


def parse_bracket_ext(br):
    # a bare cause kind (`release_content`) stands for cause_kind/none/none
    head, sep, cites = br.partition("; cites ")
    toks = split_top(head)
    cause = None
    keep = []
    for t in toks:
        if t in CAUSES:
            cause = t
        else:
            keep.append(t)
    rec, ntoks = parse_bracket(", ".join(keep) + sep + cites)
    if cause:
        rec["cause_kind"] = cause
    return rec, ntoks


def finish_cites(rec):
    rec["cites"] = expand(rec["ntoks"], None if rec["segtok"] == "all" else rec["segtok"], None if rec["event"] == "none" else rec["event"], rec["rise"])


def dflt(rec):
    return (None if rec["segtok"] == "all" else rec["segtok"], None if rec["event"] == "none" else rec["event"])


def ngroups(rec):
    """notation tokens with the cite groups opened (still notation)"""
    out = []
    ev = rec["event"] if rec["event"] != "none" else None
    for t in rec["ntoks"]:
        if t in GROUPS:
            mem = GROUPS[t] if not (t == "INST" and rec["rise"]) else INST_RISE
            out += [x.replace("{ev}", ev or "ev?") for x in mem]
        elif t == "INST" and rec["rise"]:
            out += INST_RISE
        else:
            out.append(t)
    return out


def minus(rec, atoms):
    """remove cites named in the cell's own notation (read with the record's current defaults)"""
    seg, ev = dflt(rec)
    for a in atoms:
        target = expand_atom(a, seg, ev)
        assert target in rec["cites"], (a, target, rec["cites"])
        rec["cites"].remove(target)
        flat = ngroups(rec)
        rec["ntoks"] = [x for x in flat if expand_atom(x, seg, ev) != target]


def plus(rec, atoms, at=None):
    seg, ev = dflt(rec)
    new = [expand_atom(a, seg, ev) for a in atoms]
    if at is None:
        rec["cites"] += new
        rec["ntoks"] = ngroups(rec) + list(atoms)
    else:
        rec["cites"][at:at] = new
        flat = ngroups(rec)
        rec["ntoks"] = flat[:at] + list(atoms) + flat[at:]


def replace_cites(rec, toks):
    rec["ntoks"] = list(toks)
    finish_cites(rec)


_cache = {}


def build(n):
    if n in _cache:
        return copy.deepcopy(_cache[n])
    r = SPEC[n]() if n in SPEC else fresh(n)
    _cache[n] = r
    return copy.deepcopy(r)


def derive(base, text=None, why=None, ok=None, **sets):
    r = build(base)
    r["derived"] = True
    if text is not None:
        r["text"] = text
    r.update(sets)
    return r


def D(n, base, text=None, set_=None, drop=(), add=(), repl=None, add_at=None):
    """derived record of item n: from item `base` (changes in the order: drop with base defaults, set, add, replace)"""
    it = ITEMS[n]
    r = build(base)
    r.pop("repeat_of_item", None)
    r["derived"] = True
    r["base_item"] = base
    r["ok"] = it["pf"] == "P"
    r["why"] = it["raw"].rsplit(" — ", 1)[1] if it["pf"] == "F" and " — " in it["raw"] else ""
    if drop:
        minus(r, drop)
    if set_:
        r.update(set_)
    if add:
        plus(r, add, add_at)
    if repl is not None:
        replace_cites(r, repl)
    if text is not None:
        r["text"] = text
    return r


def printed_text(n):
    m = re.match(r"^“(.*?)” ", ITEMS[n]["raw"], re.S)
    return m.group(1)


def printed_why(n):
    return ITEMS[n]["raw"].rsplit(" — ", 1)[1]


def PT(n, base, **kw):
    """derived record with the text as printed in item n"""
    return D(n, base, text=printed_text(n), **kw)


def rep(n, of):
    """item n repeats the cell of item `of` (same sentence, same fields)"""
    r = build(of)
    r["ok"] = ITEMS[n]["pf"] == "P"
    r["why"] = printed_why(n) if ITEMS[n]["pf"] == "F" else ""
    r["repeat_of_item"] = of
    r["derived"] = True
    r["base_item"] = of
    return r


# D16 text pieces
INSTALLS = "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23"
EXPECT_HOLDOUT = {"metric": HEADLINE, "segment": "platform=iOS", "relation": "none", "within_days": "none", "share_percent": "10", "duration_weeks": "2"}


def with_expect(r):
    r["expect"] = dict(EXPECT_HOLDOUT)
    return r


def t_replace(n, old, new, **kw):
    return None


def txt(base_item, old, new):
    t = build(base_item)["text"]
    assert old in t, (old, t)
    return t.replace(old, new, 1)


SPEC = {}


def spec(n):
    def deco(f):
        SPEC[n] = f
        return f
    return deco


# ---------- 8.1
@spec(2)
def _():
    return D(2, 1, repl=[])


@spec(3)
def _():
    t = build(1)["text"]
    return D(3, 1, text=" ".join([t] * 8))


@spec(4)
def _():
    r = fresh(4)
    r["others"] = list(r["cites"])
    return r


@spec(5)
def _():
    r = D(5, 4, text=printed_text(5), repl=["coverage.events_listed"])
    return r


# ---------- 8.2
SPEC[9] = lambda: PT(9, 8)
SPEC[11] = lambda: D(11, 10, drop=["window.dates"])
SPEC[13] = lambda: D(13, 12, drop=["event.ev4"])
SPEC[15] = lambda: PT(15, 14)
SPEC[17] = lambda: PT(17, 16)
SPEC[19] = lambda: PT(19, 18)
SPEC[21] = lambda: PT(21, 20, repl=["movement.change_pct", "movement.change_pp[D1]", "retention.definition[D1]"])
SPEC[23] = lambda: PT(23, 22)
SPEC[25] = lambda: PT(25, 24, drop=["split.own_change_pct(iOS)"], set_={"segtok": "Android"}, add=["split.own_change_pct"])
SPEC[28] = lambda: D(28, 27, text='The brief asks is it real; the later sections compare the change with the earlier changes.')
SPEC[31] = lambda: PT(31, 30)

# ---------- 8.3
SPEC[33] = lambda: PT(33, 32, set_={"segtok": "Android"})
SPEC[35] = lambda: D(35, 34, set_={"segtok": "iOS"})
SPEC[37] = lambda: D(37, 36, drop=["split.own_change_pct(Android)"])
SPEC[38] = lambda: PT(38, 36, set_={"segtok": "Android"})
SPEC[40] = lambda: PT(40, 39, add=["split.rate_change_pp[D1]", "retention.definition[D1]"])
SPEC[42] = lambda: PT(42, 41, drop=["split.share_of_change(iOS)", "split.share_base(iOS)"], set_={"segtok": "Android"}, add=["split.share_of_change"])
SPEC[45] = lambda: D(45, 44, drop=["retention.definition[D1]"])
SPEC[48] = lambda: PT(48, 47, repl=["movement.change_pp[D1]", "split.reversal[D1]", "retention.definition[D1]"])
SPEC[49] = lambda: PT(49, 47, repl=["split.rate_current(iOS)[D1]", "split.rate_current(Android)[D1]", "retention.definition[D1]"])
SPEC[51] = lambda: PT(51, 50, set_={"segtok": "US"}, repl=["range.current", "range.n", "range.median", "range.p_min", "looks.m"])

D13_P1 = 52
SPEC[53] = lambda: D(53, 52, text=txt(52, INSTALLS, "the installs of the scope were not read"), set_={"fixture": "noretention"}, repl=["F4C"])


def _p3():
    r = D(54, 52, text=txt(52, INSTALLS, "the daily installs of the scope were not read"), set_={"fixture": "weekcohorts"},
          drop=["installs.days_below_base", "window.length_days", "installs.first_day_below_base"])
    return r


SPEC[54] = _p3


def _p4():
    t = txt(52, "fell 49.40% and were below", "rose 49.40% and were above")
    r = D(55, 52, text=t, set_={"fixture": "rise", "rise": True})
    finish_cites(r)
    return r


SPEC[55] = _p4
SPEC[58] = lambda: D(58, 53, set_={"fixture": "weekcohorts"}, add=["installs.change_pct"])
SPEC[62] = lambda: PT(62, 60)
SPEC[63] = lambda: PT(63, 61)
SPEC[64] = lambda: PT(64, 61)
SPEC[68] = lambda: D(68, 67, drop=["retention.definition[D1]"])
SPEC[70] = lambda: PT(70, 69)
SPEC[72] = lambda: PT(72, 71, drop=["candidates.n_on_onset_day"], add=["coverage.events_listed"])
SPEC[73] = lambda: D(73, 71, set_={"fixture": "campaign_logged"})
SPEC[75] = lambda: PT(75, 74, repl=["movement.change_pp[D1]", "retention.definition[D1]"])
SPEC[76] = lambda: PT(76, 74, repl=["movement.change_pp[D1]", "retention.definition[D1]"])

# ---------- 8.4
SPEC[80] = lambda: PT(80, 79)
SPEC[82] = lambda: PT(82, 81)
SPEC[83] = lambda: rep(83, 48)
SPEC[84] = lambda: rep(84, 49)
SPEC[86] = lambda: PT(86, 85, repl=["movement.change_pct"])
SPEC[91] = lambda: PT(91, 90, set_={"fixture": "short"})
SPEC[94] = lambda: PT(94, 92, drop=["range.median"])
SPEC[95] = lambda: PT(95, 92, drop=["range.median", "range.p_min"])
SPEC[98] = lambda: D(98, 93, set_={"windows": "W1"})
SPEC[100] = lambda: PT(100, 99, set_={"section": "where", "kind": "describes", "event": "none"}, repl=["split.own_change_pct"])
SPEC[101] = lambda: PT(101, 99, set_={"section": "where", "kind": "describes", "event": "none"}, repl=["split.own_change_pct"])
SPEC[105] = lambda: PT(105, 104, set_={"section": "reasons", "kind": "hypothesis", "event": "ev5", "cause_kind": "release_content",
                                       "predicts": "rate_moves_with_movement", "check": "read_source release_notes"},
                       add=["event.ev5", "relation.in_window", "coverage.caveat"])
SPEC[108] = lambda: PT(108, 107)
SPEC[114] = lambda: PT(114, 113, set_={"section": "where", "event": "none"}, repl=["split.own_change_pct"])
SPEC[115] = lambda: PT(115, 113, set_={"segtok": "all", "event": "none"}, repl=["window.as_of"])
SPEC[121] = lambda: PT(121, 119, drop=["lifecycle.new[players]", "lifecycle.new_previous[players]"], add=["lifecycle.churned[players]"])
SPEC[122] = lambda: PT(122, 120, drop=["check.late_arriving_data"])
SPEC[124] = lambda: PT(124, 123)

# ---------- 8.5
SPEC[126] = lambda: PT(126, 125, set_={"section": "reasons", "kind": "hypothesis", "segtok": "iOS", "cause_kind": "acquisition",
                                       "predicts": "new_players_move_with_movement", "check": "read_source acquisition_calendar",
                                       "action": "none"},
                       repl=["split.own_change_pct", "installs.change_pct"])
SPEC[131] = lambda: D(131, 127, set_={"fixture": "within"})
SPEC[134] = lambda: rep(134, 123)
SPEC[138] = lambda: rep(138, 124)
SPEC[139] = lambda: PT(139, 135)
SPEC[140] = lambda: PT(140, 123, set_={"segtok": "iOS", "event": "ev5"}, repl=["brief paragraph 2", "premise.size_agrees", "premise.cause_event", "event.ev5"])

# D15 Pass 1 repeats D8 Pass 1
SPEC[141] = lambda: rep(141, 127)

# ---------- 8.6
SPEC[146] = lambda: D(146, 141, set_={"check": "none"})
SPEC[147] = lambda: D(147, 142, set_={"check": "holdout"})
SPEC[148] = lambda: D(148, 142, drop=["relation.in_window"])


def _d16_order_p1():
    r = fresh(167)
    r["expect"] = dict(EXPECT_HOLDOUT)
    return r


SPEC[167] = _d16_order_p1
SPEC[155] = lambda: D(155, 167, drop=["gate.state"])      # `Pass 1` of the D16 row has no gate.state: see ex-A.md (open issue)

# the free text action (kind acts): `Pass 1`
FT_FIRST = "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group"
SPEC[157] = lambda: D(157, 156, text=txt(156, "data and definition or tracking change", "data, definition or tracking change, players tie-out and parts sum to total"),
                       set_={"fixture": "lean"})
NO_RET = "; and the retention contrast has too few comparable cohort days"
SPEC[158] = lambda: D(158, 156, text=txt(156, ", and the retention contrast has too few comparable cohort days", ""), set_={"fixture": "retention6w"})


def _ft_f2():
    r = D(159, 157)
    seg, ev = dflt(r)
    i = r["cites"].index(expand_atom("gate.unread", seg, ev))
    minus(r, ["gate.unread"])
    plus(r, ["check.partial_window", "check.late_arriving_data", "check.definition_or_tracking_change", "check.players_tie_out",
             "check.parts_sum_to_total"], at=i)
    assert len(r["cites"]) == 18, len(r["cites"])
    return r


SPEC[159] = _ft_f2
SPEC[160] = lambda: D(160, 156, set_={"prior": []})
SPEC[161] = lambda: D(161, 156, text=txt(156, FT_FIRST, "Revert iOS 3.4 because the tutorial caused the iOS fall from 10% of new iOS players"))
SPEC[162] = lambda: D(162, 156, text=txt(156, FT_FIRST, "Roll back iOS 3.4 for iOS players to undo the iOS fall"))
SPEC[163] = lambda: D(163, 156, text=txt(156, "precedes the onset of iOS by 4 days", "shipped as the iOS fall began"))
SPEC[164] = lambda: D(164, 156, text=txt(156, "the log may be incomplete; ", ""))
SPEC[165] = lambda: D(165, 156, text=txt(156, "iOS 3.4 tutorial", "lone listed release iOS 3.4"))

RUN_INST_CLAUSE = "; " + INSTALLS
SPEC[168] = lambda: with_expect(fresh(168))
SPEC[169] = lambda: D(169, 167, text=txt(167, RUN_INST_CLAUSE, ""), set_={"fixture": "installs_up", "prior": []}, repl=["PA"])
SPEC[170] = lambda: D(170, 167, set_={"prior": []})
SPEC[171] = lambda: D(171, 167, set_={"prior": [["investigate", "acquisition", "split_by platform", "platform=iOS"]]})
SPEC[172] = lambda: D(172, 167, set_={"prior": [["investigate", "acquisition", "read_source acquisition_calendar", "platform=Android"]]})
SPEC[173] = lambda: D(173, 167, set_={"prior": [PRIOR_NAMES["ACQ"] + ["dropped"]]})
SPEC[174] = lambda: D(174, 169, set_={"prior": [list(PRIOR_NAMES["ACQ"])], "fixture": "case"})
SPEC[175] = lambda: D(175, 169, set_={"fixture": "installs_small"})
SPEC[176] = lambda: D(176, 167, text=txt(167, "2, 1 of them in its scope", "3, 2 of them in its scope"),
                       set_={"fixture": "campaign_logged", "prior": [list(PRIOR_NAMES["ACQ"]), list(PRIOR_NAMES["CAMP"])]})
SPEC[177] = lambda: D(177, 176, set_={"prior": [list(PRIOR_NAMES["ACQ"])]})


def _camp_f2():
    t = txt(176, "holdout of iOS 3.4 for 10% of new iOS players for 2 weeks", "pause of iOS paid acquisition pause and read the move within 14 days")
    r = D(178, 176, text=t, set_={"event": "ev7", "cause_kind": "campaign", "predicts": "new_players_move_with_movement", "check": "pause",
                                  "prior": [list(PRIOR_NAMES[x]) for x in ("ACQ", "CAMP", "REL")]},
          repl=["INST", "event.ev7", "gate.state", "gate.unread", "relation.overlaps", "relation.overlaps_in_scope", "parameters.L",
                "coverage.caveat", "parameters.within_days"])
    r["expect"] = {"metric": HEADLINE, "segment": "platform=iOS", "relation": "?", "within_days": "14", "share_percent": "none",
                   "duration_weeks": "none"}
    return r


SPEC[178] = _camp_f2
SPEC[180] = lambda: D(180, 167, text=txt(167, ", and the retention contrast has too few comparable cohort days", ""), set_={"fixture": "retention6w"})
SPEC[181] = lambda: D(181, 167, text=txt(167, "iOS 3.4", "iOS 3.2"), set_={"event": "ev2"}, repl=["PA", "INST"])
SPEC[183] = lambda: D(183, 167, text=txt(167, "for 10% of new iOS players", "for 20% of new iOS players"))


# ---------------------------------------------------------------- main
def main():
    recs = []
    cell = 0
    notes = {"derived": [], "repeats": [], "kept_fields_disagree": [], "skipped": {}}
    for n in sorted(ITEMS):
        it = ITEMS[n]
        if n in POINTERS:
            notes["skipped"][n] = "pointer"
            continue
        cell += 1
        if n in REPORT_TEXT:
            notes["skipped"][n] = "report text (cell %d)" % cell
            continue
        r = build(n)
        sec = ROWSEC[it["line"]]
        label = it["row"]
        enum_seg = SEG_ENUM[r["segtok"]]
        rec = {
            "id": row_id(label, sec), "ok": r["ok"], "why": r["why"], "section": r["section"], "kind": r["kind"], "text": r["text"],
            "cites": r["cites"], "metric": r["metric"], "windows": r["windows"], "segment": enum_seg, "event": r["event"], "age": r["age"],
            "cause_kind": r["cause_kind"], "predicts": r["predicts"], "check": r["check"], "action": r["action"], "expect": r["expect"],
            "fixture": r["fixture"], "others": r["others"], "prior": r["prior"],
            "row": sec + " " + label, "cell": cell, "line": it["line"], "repeat_of": None, "battery": False,
            "notation_cites": r["ntoks"], "_item": n, "_derived": r["derived"], "_base": r.get("base_item"), "_repeat_item": r.get("repeat_of_item"),
        }
        recs.append(rec)
    item2cell = {r["_item"]: r["cell"] for r in recs}
    # cell numbers of skipped items (they were counted in `cell` above) are not needed for repeats (repeats point at records)
    for r in recs:
        if r["_repeat_item"] is not None:
            r["repeat_of"] = item2cell[r["_repeat_item"]]
    return recs, notes


if __name__ == "__main__":
    recs, notes = main()
    print(len(recs), "records")
    for r in recs:
        print(r["cell"], r["_item"], r["id"], r["ok"], r["segment"], r["event"], r["fixture"], len(r["cites"]), r["text"][:60].replace("\n", " "))
