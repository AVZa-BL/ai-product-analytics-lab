"""Attack library for the gates lens: build typed drafts over fixtures and run the real checks.

Run with: PYTHONPATH=<copy>/src:<copy> python3.12 script.py
"""
from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path
from typing import Any

from analyst_iv_diagnose import draft, verify
from analyst_iv_diagnose.gates import ACTIONS
from tests import recipes
from tests import rules_harness as h

LOGFILE = Path(__file__).parent / "attack_log.jsonl"
M = "Daily active players"


def fixture(name):
    return h.fixture(name)


def id_of(fx, location):
    return h.id_of(fx.ledger, location)


# ---------------------------------------------------------------- cite groups (locations)
def ev(e, stat):
    return f'event|ev="{e}"|stat="{stat}"'


def gate(e, stat):
    return f'gate|ev="{e}"|stat="{stat}"'


def rel(e, stat, seg="platform=iOS", metric=M):
    return f'relation|metric="{metric}"|win="W1"|seg="{seg}"|ev="{e}"|stat="{stat}"'


def par(name, stat="value"):
    return f'parameters|name="{name}"|stat="{stat}"'


CAVEAT = 'coverage|stat="caveat"'


def inst(stat, seg="platform=iOS", dim="platform"):
    return f'installs|win="W1"|dim="{dim}"|seg="{seg}"|stat="{stat}"'


def split(stat, seg="platform=iOS", dim="platform", metric=M):
    return f'split|metric="{metric}"|win="W1"|dim="{dim}"|seg="{seg}"|stat="{stat}"'


def check(name):
    return f'check|name="{name}"|stat="state"'


def PA(e="ev5", seg="platform=iOS", extra_params=("share_percent", "duration_weeks"), metric=M):
    return [
        ev(e, "description"),
        gate(e, "state"),
        gate(e, "unread"),
        rel(e, "overlaps", seg, metric),
        rel(e, "overlaps_in_scope", seg, metric),
        par("L"),
        CAVEAT,
        *[par(p, "list") for p in extra_params],
    ]


def INST(seg="platform=iOS", dim="platform"):
    return [
        inst("change_pct", seg, dim),
        inst("days_below_base", seg, dim),
        inst("first_day_below_base", seg, dim),
        'window|win="W1"|stat="length_days"',
    ]


# ---------------------------------------------------------------- sentence builder
_TYPED = ("section", "kind", "metric", "windows", "segment", "event", "age", "cause_kind",
          "predicts", "check", "action")
_NO_EXPECT = dict.fromkeys(("metric", "segment", "relation", "within_days", "share_percent",
                            "duration_weeks"), "none")


def S(text, cites, section="recommendations", kind="describes", expect=None, **typed):
    row = dict.fromkeys(_TYPED, "none")
    row.update(section=section, kind=kind, **typed)
    row["text"] = text
    row["cites"] = list(cites)
    row["expect"] = {**_NO_EXPECT, **(expect or {})}
    return row


def to_json(fx, rows):
    out = []
    for r in rows:
        r = dict(r)
        r["cites"] = [c if (c.startswith("E") and c[1:].isdigit()) else id_of(fx, c) for c in r["cites"]]
        out.append(r)
    return json.dumps({"sentences": out})


def parse(fx, rows, strict=False):
    closed = fx.closed if strict else dataclasses.replace(fx.closed, actions=ACTIONS)
    return draft.parse_report(to_json(fx, rows), closed)


def problems(fx, rows, strict=False):
    rep = parse(fx, rows, strict)
    return rep, verify.verify(rep, fx.ledger, fx.gates, fx.closed)


def kept_set(fx, rep):
    """The loop of run_draft after the repairs: drop what fails until clean."""
    kept = rep
    dropped = []
    while True:
        left = verify.verify(kept, fx.ledger, fx.gates, fx.closed)
        if not left:
            return kept, dropped
        kept, more = verify.drop_failed(kept, left)
        if not more:
            raise RuntimeError("bug: still fails")
        dropped += more


# ---------------------------------------------------------------- the log
CLASSES: dict[str, list[int]] = {}


def record(cls, label, should_accept, accepted, why="", extra=None):
    """accepted: whether the target sentence reached the kept set with no problem."""
    wrong = (accepted != should_accept)
    kind = ""
    if wrong:
        kind = "FALSE ACCEPT" if accepted else "FALSE STOP"
    rec = dict(cls=cls, label=label, should_accept=should_accept, accepted=accepted,
               wrong=wrong, kind=kind, why=why[:600])
    if extra:
        rec["extra"] = extra
    with LOGFILE.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    tag = f"[{kind}]" if wrong else "[ok]"
    print(f"{tag:14} {cls:28} {label}  -> {'ACCEPT' if accepted else 'refuse'}: {why[:200]}")
    return rec


def attempt(cls, label, fx, rows, should_accept, target=-1, strict=False):
    """Run rows through the full verify; the target sentence's problems decide."""
    try:
        rep, probs = problems(fx, rows, strict)
    except Exception as e:  # parse error: the sentence never reaches the verifier
        return record(cls, label, should_accept, False, f"PARSE/RUN ERROR {type(e).__name__}: {str(e)[:300]}")
    t = rep.sentences[target]
    mine = [p for p in probs if p.where == t.id]
    # also run the kept-set closure: the target must survive
    kept, dropped = kept_set(fx, rep)
    survives = any(s.id == t.id for s in kept.sentences)
    why = "; ".join(f"{p.code} {p.message}" for p in mine) or ("(dropped in closure)" if not survives else "")
    return record(cls, label, should_accept, (not mine) and survives, why)


# ---------------------------------------------------------------- standard sentences
def acq_investigate(seg="platform=iOS", sources="acquisition_calendar", text=None, cites=None,
                    segment_label="iOS", dim_label="iOS"):
    return S(
        text or f"Read the acquisition calendar for {segment_label}: iOS installs fell 49.40% while iOS daily active players fell 12.07%.",
        cites or [inst("change_pct"), split("own_change_pct")],
        kind="hypothesis", metric=M, windows="W1", segment=seg, cause_kind="acquisition",
        predicts="new_players_move_with_movement", check=f"read_source {sources}", action="investigate",
    )


HOLDOUT_TXT = ("Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; "
               "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, "
               "first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; "
               "the log may be incomplete; partial window, late-arriving data and definition or tracking change "
               "could not be checked, and the retention contrast has too few comparable cohort days.")


def holdout(text=HOLDOUT_TXT, cites=None, **over):
    kw = dict(kind="hypothesis", metric=M, windows="W1", segment="platform=iOS", event="ev5",
              cause_kind="release_content", predicts="segment_holds_movement", check="holdout",
              action="run_check",
              expect=dict(metric=M, segment="platform=iOS", relation="none", share_percent="10",
                          duration_weeks="2"))
    kw.update(over)
    return S(text, cites if cites is not None else PA() + INST(), **kw)


# ---------------------------------------------------------------- text builders from the ledger
def val(fx, location, default=None):
    for e in fx.ledger:
        if e.location == location:
            return e.text
    if default is not None:
        return default
    raise KeyError(location)


def gate_of(fx, e):
    return next(g for g in fx.gates.events if g.ev == e)


def unchecked_clause(g):
    from analyst_iv_diagnose.hypotheses import UNREAD_PHRASES
    from analyst_iv_diagnose.quality import SHORT_NAMES
    names = [u for u in g.unread if u in SHORT_NAMES.values()]
    phrases = [u for u in g.unread if u in UNREAD_PHRASES]
    if not names:
        return ", and ".join(phrases) + " were not read" if False else "; ".join(phrases)
    head = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    clause = f"{head} could not be checked"
    for p in phrases:
        clause += f", and {p}"
    return clause


def installs_clause(fx, seg="platform=iOS"):
    label = seg.partition("=")[2]
    pct = val(fx, inst("change_pct", seg), default="")
    if not pct:
        return None
    days = val(fx, inst("days_below_base", seg), default="") or None
    first = val(fx, inst("first_day_below_base", seg), default="") if days is not None else None
    length = val(fx, 'window|win="W1"|stat="length_days"')
    side = "fell" if float(pct) < 0 else "rose"
    p = pct.lstrip("-")
    if days is not None and first and first[:1].isdigit():
        return (f"{label} installs {side} {p}% and were below the same weekday of the base week "
                f"on {days} of the {length} days, first on {first}")
    return None


def counts_clause(fx, e="ev5", seg="platform=iOS"):
    o = val(fx, rel(e, "overlaps", seg), default="0")
    i = val(fx, rel(e, "overlaps_in_scope", seg), default="0")
    L = val(fx, par("L"))
    return f"other listed events within {L} days of the onset: {o}, {i} of them in its scope"


def typed_text(fx, e="ev5", check_="holdout", share="10", weeks="2", days="14", scope_label="iOS",
               with_installs=True, with_counts=True, with_incomplete=True, with_unread=True, name=None):
    g = gate_of(fx, e)
    name = name or g.name
    if check_ in ("holdout", "ramp", "experiment"):
        head = f"Run a {check_} of {name} for {share}% of new {scope_label} players for {weeks} weeks"
    else:
        head = f"Run a {check_} of {name} and read the move within {days} days"
    clauses = [head]
    if with_installs:
        ic = installs_clause(fx)
        if ic and any(r.fit.state == "fits" for r in g.rivals):
            clauses.append(ic)
    if with_counts:
        clauses.append(counts_clause(fx, e))
    if with_incomplete:
        clauses.append("the log may be incomplete")
    if with_unread:
        clauses.append(unchecked_clause(g))
    return "; ".join(clauses) + "."


def free_text(fx, e="ev5", first=None, with_f3=False, **kw):
    g = gate_of(fx, e)
    first = first or f"Hold back the {g.name} tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group"
    clauses = [first]
    if with_f3:
        lag = val(fx, rel(e, "lag_start"))
        clauses.append(f"{g.name} precedes the onset of iOS by {lag} days")
    ic = installs_clause(fx)
    if kw.get("with_installs", True) and ic and any(r.fit.state == "fits" for r in g.rivals):
        clauses.append(ic)
    if kw.get("with_counts", True):
        clauses.append(counts_clause(fx, e))
    if kw.get("with_incomplete", True):
        clauses.append("the log may be incomplete")
    if kw.get("with_unread", True):
        clauses.append(unchecked_clause(g))
    return "; ".join(clauses) + "."


def free_row(fx, text, e="ev5", cites=None, **over):
    kw = dict(kind="acts", metric=M, windows="W1", segment="platform=iOS", event=e,
              cause_kind="release_content", action="product_action")
    kw.update(over)
    return S(text, cites if cites is not None else PA(e) + [rel(e, "lag_start")] + INST(), **kw)


def typed_row(fx, text, e="ev5", cites=None, check_="holdout", **over):
    shared = check_ in ("holdout", "ramp", "experiment")
    expect = dict(metric=M, segment="platform=iOS",
                  relation="none" if shared else "inside_range",
                  share_percent="10" if shared else "none", duration_weeks="2" if shared else "none",
                  within_days="none" if shared else "14")
    extra = ("share_percent", "duration_weeks") if shared else ("within_days",)
    kw = dict(kind="hypothesis", metric=M, windows="W1", segment="platform=iOS", event=e,
              cause_kind="release_content", predicts="segment_holds_movement", check=check_,
              action="run_check", expect=expect)
    kw.update(over)
    return S(text, cites if cites is not None else PA(e, extra_params=extra) + INST(), **kw)


def have(fx, locs):
    present = {e.location for e in fx.ledger}
    return [l for l in locs if l in present]


def acq(fx, seg="platform=iOS", sources="acquisition_calendar", label="iOS"):
    """The acquisition investigation as the contract writes it, per what the fixture holds."""
    if inst("change_pct", seg) in {e.location for e in fx.ledger}:
        pct = val(fx, inst("change_pct", seg)).lstrip("-")
        side = "fell" if val(fx, inst("change_pct", seg)).startswith("-") else "rose"
        text = f"Read the {sources.replace('_', ' ')} for {label}: {label} installs {side} {pct}% while {label} daily active players fell {val(fx, split('own_change_pct', seg)).lstrip('-')}%."
        cites = [inst("change_pct", seg), split("own_change_pct", seg)]
        predicts = "new_players_move_with_movement"
    else:
        text = f"Read the {sources.replace('_', ' ')} for {label}: {label} daily active players fell 12.07%; the installs of {label} were not read."
        cites = [split("own_change_pct", seg)]
        predicts = "none"
    return S(text, cites, kind="hypothesis", metric=M, windows="W1", segment=seg,
             cause_kind="acquisition", predicts=predicts, check=f"read_source {sources}",
             action="investigate")


# ---------------------------------------------------------------- fixtures from files (own addition)
def fx_from_files(files, current=None, base=None):
    d = recipes.Data(files=files, current=current, base=base) if "current" in recipes.Data.__dataclass_fields__ else recipes.Data(files=files)
    return h._run(d)


# ---------------------------------------------------------------- run a rules row against any Fixture (own addition)
def run_row(fx, row):
    """The problems of the last sentence of a rules row, built against the fixture `fx` (not the row's own)."""
    def ids(locs):
        return [h.id_of(fx.ledger, l) for l in locs]
    cites = ids(row["cites"])
    context = []
    if row.get("others"):
        context.append(h._written(section="what_moved", kind="describes", cites=ids(row["others"])))
    for action, cause_kind, check, segment, *dropped in row.get("prior") or []:
        if not dropped:
            context.append(h._written(section="recommendations", kind="hypothesis", cites=cites,
                                      action=action, cause_kind=cause_kind, check=check, segment=segment))
    own = {k: row[k] for k in (*h._TYPED, "text")}
    own |= {"cites": cites, "expect": row["expect"] or dict(h._NO_EXPECT)}
    closed = dataclasses.replace(fx.closed, actions=ACTIONS)
    rep = draft.parse_report(json.dumps({"sentences": [*context, own]}), closed)
    probs = verify.verify(rep, fx.ledger, fx.gates, fx.closed)
    last = rep.sentences[-1].id
    return [p for p in probs if p.where == last]
