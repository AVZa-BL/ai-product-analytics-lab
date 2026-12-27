"""Helpers for the ex-B export: slots, notation, cite groups (stdlib only)."""
import re
from cells import tables

H = "Daily active players"
R = "D1 retention of installs"
PLY = "players"
SECTIONS = ["premise", "what_moved", "range", "where", "coincides", "reasons", "conclusions", "recommendations"]
KINDS = ["describes", "accounts", "coincides", "hypothesis", "acts"]
ACTIONS = ["provide_data", "rerun_when_complete", "fix_tracking", "monitor", "investigate", "run_check", "product_action"]
FIXTURES = ["short", "tiny", "within", "partial_failed", "noretention", "tier", "daypair", "retention6w", "lean", "ratio",
            "weekcohorts", "installs_up", "installs_small", "rise", "campaign_logged"]
CAUSE = ["release_content", "acquisition", "campaign", "holiday", "instrumentation", "other_external"]
SEGMAP = {"all": "all", "iOS": "platform=iOS", "Android": "platform=Android", "US": "country=US",
          "iOS;US": "platform=iOS;country=US", "tier=2": "tier=2"}

class Slot:
    def __init__(self, n, line, sec, label, pf, idx, raw):
        self.n, self.line, self.sec, self.label, self.pf, self.idx, self.raw = n, line, sec, label, pf, idx, raw
        self.row = f"{sec} {label}"
    @property
    def tag(self): return f"{self.pf}{self.idx}"
    def kind(self):
        r = self.raw
        if r.startswith("“"): return "own"
        if r.startswith("see the rows"): return "see"
        if r.startswith("as D") or r.startswith("the last Fail of D13"): return "pointer"
        if self.label.startswith("D17"): return "report"
        return "derived"

def slots():
    out = []; n = 0
    for sec, hdr, rows in tables():
        if "Pass" not in hdr: continue
        pi, fi = hdr.index("Pass"), hdr.index("Fail")
        for ln, cells in rows:
            for pf, ci in (("P", pi), ("F", fi)):
                for k, e in enumerate(cells[ci].split("<br>"), 1):
                    n += 1
                    out.append(Slot(n, ln, sec, cells[0], pf, k, e))
    return out

def own_parts(raw):
    """(text, bracket, why) of an own-sentence slot."""
    assert raw.startswith("“")
    end = raw.index("” (")
    text = raw[1:end]
    rest = raw[end + 2:]
    assert rest.startswith("(")
    depth = 0
    for i, ch in enumerate(rest):
        if ch == "(": depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0: break
    bracket = rest[1:i]
    tail = rest[i + 1:]
    why = tail[len(" — "):] if tail.startswith(" — ") else ""
    assert tail == "" or tail.startswith(" — "), tail
    return text, bracket, why

def split_dash(raw):
    """(body, why) for a derived/pointer/report slot."""
    if " — " in raw:
        body, why = raw.split(" — ", 1)
        return body, why
    return raw, ""

def parse_bracket(b):
    """Split a bracket into (fields part, cites part or None)."""
    m = re.search(r"(?:;|^| )cites (.*)$", b)
    if m and not m.group(1).startswith(("without", "with ", "nothing")):
        return b[:m.start()], m.group(1)
    return b, None

def split_cites(s):
    s = s.replace("`", "")
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(": depth += 1
        if ch == ")": depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    return out

# ---- cite groups (section 1), expanded with the declared segment and event ----
def EVC(ev, s):
    return [f"event.{ev}", f"relation.in_window({s}, {ev})", "coverage.caveat"]
def LAG(ev, s):
    return f"relation.lag_start({s}, {ev})"
def F4C(ev, s):
    return [f"event.{ev}", LAG(ev, s), f"relation.in_window({s}, {ev})", "coverage.events_listed", "parameters.L",
            f"candidates.n_in_L({s})", f"candidates.n_window_scope({s})", f"candidates.n_days_at_least({s})",
            f"candidates.n_days_checked({s})", "coverage.caveat"]
def PA(ev, s):
    return [f"event.{ev}", f"gate.state({ev})", f"gate.unread({ev})", f"relation.overlaps({s}, {ev})",
            f"relation.overlaps_in_scope({s}, {ev})", "parameters.L", "coverage.caveat", "parameters.share_percent",
            "parameters.duration_weeks"]
def INST(s, rise=False):
    d = "above" if rise else "below"
    return [f"installs.change_pct({s})", f"installs.days_{d}_base({s})", f"installs.first_day_{d}_base({s})", "window.length_days"]

# ---- metric / age implied by cites ----
def base_of(c):
    return re.sub(r"\(.*?\)", "", c.split("[")[0]).split("@")[0]
def fam(c): return base_of(c).split(".")[0]
def implied_age(cites):
    return "1" if any("[D1]" in c for c in cites) else "none"
def implied_metric(cites):
    """The metric a sentence declares, read from its cites: the retention metric for a retention cite (age [D1], retention,
    contrast), the players' metric for a lifecycle cite, none for a sentence that cites only installs (and window) entries
    (contract 7.1, D13 installs), else the header's metric."""
    fams = [fam(c) for c in cites]
    if any("[D1]" in c for c in cites) or any(f in ("retention", "contrast") for f in fams): return {R}
    if "lifecycle" in fams: return {PLY}
    if fams and all(f in ("installs", "window") for f in fams) and "installs" in fams: return set()
    return {H}
SEG_FAMS = {"movement", "split", "range", "relation", "retention", "installs", "candidates", "lifecycle", "contrast"}
def implied_segment(cites):
    return "all" if any(fam(c) in SEG_FAMS for c in cites) else "none"
