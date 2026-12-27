"""ex-A helper library (stdlib only): parse the bracket notation of contract section 1 and expand the cites.

Reads work-ex-A/items.txt (one line per printed `<br>`-item of the Pass/Fail cells of contract section 8, written by list.py).
"""
import re

G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
W = G + "/work-ex-A"

HEADLINE = "Daily active players"
RETENTION = "D1 retention of installs"
PLAYERS = "?"  # the contract names the players' metric only by the notation token [players]: "?" (open issue)

KINDS = {"describes", "accounts", "coincides", "hypothesis", "acts"}
ACTIONS = {"provide_data", "rerun_when_complete", "fix_tracking", "monitor", "investigate", "run_check", "product_action"}
FIXTURES = {"case", "short", "tiny", "within", "partial_failed", "noretention", "tier", "daypair", "retention6w", "lean",
            "ratio", "weekcohorts", "installs_up", "installs_small", "rise", "campaign_logged"}
SEGS = {"all", "iOS", "Android", "US", "iOS;US", "tier=2"}
SEG_ENUM = {"all": "all", "iOS": "platform=iOS", "Android": "platform=Android", "US": "country=US", "ROW": "country=ROW",
            "iOS;US": "platform=iOS;country=US", "tier=2": "tier=2"}
PRIOR_NAMES = {
    "ACQ": ["investigate", "acquisition", "read_source acquisition_calendar", "platform=iOS"],
    "CAMP": ["investigate", "campaign", "read_source marketing_calendar", "platform=iOS"],
    "REL": ["investigate", "release_content", "read_source release_notes", "platform=iOS"],
}

# families and the location keys that make a cite depend on the declared segment / event (contract 3.4)
SEG_FAMILIES = {"split", "range", "relation", "candidates", "installs", "contrast", "retention"}
EV_FAMILIES = {"relation", "gate", "contrast"}
SEG_FREE_STATS = {("retention", "definition")}  # read as a seg `all` entry: kept bare (open issue)

GROUPS = {
    "EVC": ["event.{ev}", "relation.in_window", "coverage.caveat"],
    "F4C": ["event.{ev}", "relation.lag_start", "relation.in_window", "coverage.events_listed", "parameters.L",
            "candidates.n_in_L", "candidates.n_window_scope", "candidates.n_days_at_least", "candidates.n_days_checked",
            "coverage.caveat"],
    "PA": ["event.{ev}", "gate.state", "gate.unread", "relation.overlaps", "relation.overlaps_in_scope", "parameters.L",
           "coverage.caveat", "parameters.share_percent", "parameters.duration_weeks"],
    "INST": ["installs.change_pct", "installs.days_below_base", "installs.first_day_below_base", "window.length_days"],
}
INST_RISE = ["installs.change_pct", "installs.days_above_base", "installs.first_day_above_base", "window.length_days"]


def split_top(s, sep=","):
    """split on `sep` outside parentheses and square brackets"""
    out, cur, depth = [], [], 0
    for ch in s:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == sep and depth == 0:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur).strip())
    return [x for x in out if x]


ATOM = re.compile(r"^(?P<fam>[a-z_]+)\.(?P<stat>\(all\)|[A-Za-z0-9_]+)(?:\((?P<args>[^)]*)\))?(?P<age>\[[^\]]*\])?$")


def expand_atom(tok, seg, ev, rise=False):
    """one notation atom -> the cite as `family.stat(seg, ev)[age]` with the declared defaults applied"""
    if tok.startswith("brief paragraph"):
        return tok
    m = ATOM.match(tok)
    assert m, tok
    fam, stat, args, age = m.group("fam"), m.group("stat"), m.group("args"), m.group("age") or ""
    a_seg = a_ev = None
    if args is not None:
        for a in [x.strip() for x in args.split(",")]:
            if re.fullmatch(r"ev\d+", a):
                a_ev = a
            else:
                a_seg = a
    use_seg = a_seg if a_seg is not None else seg
    use_ev = a_ev if a_ev is not None else ev
    parts = []
    if fam in SEG_FAMILIES and (fam, stat) not in SEG_FREE_STATS and use_seg not in (None, "all"):
        parts.append(use_seg)
    if fam in EV_FAMILIES and use_ev:
        parts.append(use_ev)
    if fam == "event" and not re.fullmatch(r"ev\d+", stat):
        if use_ev:
            parts.append(use_ev)
    suffix = "(" + ", ".join(parts) + ")" if parts else ""
    return f"{fam}.{stat}{suffix}{age}"


def expand(tokens, seg, ev, rise=False):
    out = []
    for t in tokens:
        if t in GROUPS or t == "INST":
            members = INST_RISE if (t == "INST" and rise) else GROUPS[t]
            for mem in members:
                mem = mem.replace("{ev}", ev or "ev?")
                out.append(expand_atom(mem, seg, ev))
        else:
            out.append(expand_atom(t, seg, ev))
    return out


def tokens_of(cites_str):
    return split_top(cites_str.replace("`", ""))


def parse_bracket(br):
    """`what_moved; cites a, b` -> field dict (no metric/age yet) + notation token list"""
    head, _, cites = br.partition("; cites ")
    toks = split_top(head)
    rec = {"section": toks[0], "kind": "describes", "windows": "W1", "segtok": "all", "event": "none", "cause_kind": "none",
           "predicts": "none", "check": "none", "action": "none", "fixture": "case", "prior": []}
    i = 1
    while i < len(toks):
        t = toks[i]
        if t in KINDS:
            rec["kind"] = t
        elif t == "W0":
            rec["windows"] = "W0"
        elif t in SEGS:
            rec["segtok"] = t
        elif re.fullmatch(r"ev\d+", t):
            rec["event"] = t
        elif "/" in t:
            ck, pr, ch = t.split("/", 2)
            rec["cause_kind"], rec["predicts"], rec["check"] = ck, pr, ch
        elif t in ACTIONS:
            rec["action"] = t
        elif t in FIXTURES:
            rec["fixture"] = t
        elif t.startswith("after "):
            names = [t[6:]]
            while i + 1 < len(toks) and toks[i + 1] in PRIOR_NAMES:
                i += 1
                names.append(toks[i])
            rec["prior"] = [list(PRIOR_NAMES[n]) for n in names]
        else:
            raise ValueError(f"unclassified bracket token {t!r} in {br!r}")
        i += 1
    return rec, (tokens_of(cites) if cites else [])


def has_age(tokens):
    return any(re.search(r"\[D1\]", t) for t in tokens)


def metric_for(expanded):
    fams = [c.split(".")[0] for c in expanded]
    if any(f == "lifecycle" for f in fams):
        return PLAYERS
    if any(("[D1]" in c) or c.startswith(("retention.", "contrast.")) for c in expanded):
        return RETENTION
    metric_fams = {f for f in fams if f in ("movement", "split", "range", "relation", "funnel", "premise")}
    if fams and all(f in ("installs", "window") for f in fams) and any(f == "installs" for f in fams):
        return "none"
    return HEADLINE
