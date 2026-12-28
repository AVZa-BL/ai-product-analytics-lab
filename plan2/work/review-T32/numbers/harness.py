"""Run the built code on a folder and compare with ref.py."""
import datetime as dt
from fractions import Fraction as F
from pathlib import Path

import ref
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

ROLES = {"header": "header.md", "breakdown": "breakdown.csv", "brief": "brief.md",
         "changelog": "changelog.csv", "players": "players.csv"}


def run(folder, roles=("header", "breakdown", "brief", "changelog"), current=None, base=None):
    folder = Path(folder)
    req = DiagnoseRequest(paths={r: folder / ROLES[r] for r in roles if (folder / ROLES[r]).exists()},
                          current=current, base=base, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
    return prepare(req)


def entries(prep, family):
    """{(sorted keys tuple): (text, withheld)} for a family."""
    out = {}
    for e in prep.ledger:
        if family_of(e.location) == family:
            k = parse(e.location).keys
            out[tuple(sorted(k.items()))] = (e.text, e.withheld)
    return out


def get(prep, family, **keys):
    keys = {k: v for k, v in keys.items()}
    for e in prep.ledger:
        if family_of(e.location) == family:
            k = parse(e.location).keys
            if all(k.get(a) == b for a, b in keys.items()):
                return e.text if not e.withheld else ("<withheld:" + e.text + ">")
    return None


def ref_all(folder):
    """The reference's relations, candidates, coverage for the files of a folder (or None)."""
    folder = Path(folder)
    head = ref.read_header(folder / "header.md")
    cur = ref.rng(head["current"])
    base = ref.rng(head["base"])
    rows = ref.read_rows(folder / "breakdown.csv")
    dims = [c for c in rows[0].keys() if c not in ("period", "value")]
    cells_ser, total = ref.series_from(rows, dims)
    dser = ref.dim_series(cells_ser, dims)
    dser["all"] = total
    agg = head.get("aggregation")
    cellsum = {}
    for key, ser in cells_ser.items():
        b = ref.window_sum(ser, ref.days(*base)); c = ref.window_sum(ser, ref.days(*cur))
        if agg == "mean":
            b /= 7; c /= 7
        cellsum[key] = (b, c)
    events = ref.read_events(folder / "changelog.csv")
    ch = ref.earlier_changes(total, *cur)
    if ch is None:
        return dict(events=events, rels={}, cands={}, cov=ref.coverage(events), pos=None, onsets={})
    pos = ref.position(ch)
    direction = "fall" if ch[0] < 0 else "rise"
    onsets = {}
    result = dict(events=events, pos=pos, onsets=onsets, ch=ch)
    result["cov"] = ref.coverage(events)
    if pos != "beyond_all" or len(dims) == 0:
        result.update(rels={}, cands={})
        return result
    onsets["all"] = ref.onset(total, base[0], cur[1], direction)
    for seg in dict.fromkeys(e.scope_text for e in events):
        if seg == "all" or seg not in dser:
            continue
        chs = ref.earlier_changes(dser[seg], *cur)
        if chs is None:
            continue   # series_range raises ValueError -> no onset entry
        onsets[seg] = ref.onset(dser[seg], base[0], cur[1], direction)
    rels = ref.relations(events, cellsum, dims, onsets)
    cands = ref.candidates(events, onsets, rels, base[0], cur[1])
    result.update(rels=rels, cands=cands)
    return result
