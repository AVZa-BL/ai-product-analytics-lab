"""Attack library for the verifier, part 2 (words). Run with
PYTHONPATH=<copy>/src:<copy> and the sandbox venv python. Fixtures are built once per process."""

from __future__ import annotations

import dataclasses
import inspect
import json
import sys
import time
from collections.abc import Sequence
from typing import Any

from analyst_iv_diagnose import draft
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose import verify_claims
from tests import rules_harness as h

DAU = "Daily active players"
D1 = "D1 retention of installs"
NONE = "none"

# ---- cite shorthands (locations) -------------------------------------------------------------


def mov(stat, metric=DAU, age=None):
    k = dict(metric=metric, win="W1", seg="all", stat=stat)
    if age:
        k["age"] = age
    return make("movement", **k)


def split(stat, seg, dim=None, metric=DAU, age=None):
    dim = dim or seg.split("=")[0]
    k = dict(metric=metric, win="W1", dim=dim, seg=seg, stat=stat)
    if age:
        k["age"] = age
    return make("split", **k)


def rng(stat, seg="all", win="W1", metric=DAU):
    return make("range", metric=metric, win=win, seg=seg, stat=stat)


def ev(evid, stat="description"):
    return make("event", ev=evid, stat=stat)


def rel(evid, stat, seg="platform=iOS", metric=DAU):
    return make("relation", metric=metric, win="W1", seg=seg, ev=evid, stat=stat)


def cand(stat, seg="platform=iOS"):
    return make("candidates", win="W1", seg=seg, stat=stat)


def cov(stat):
    return make("coverage", stat=stat)


def par(name, stat="value"):
    return make("parameters", name=name, stat=stat)


def win(stat, w="W1"):
    return make("window", win=w, stat=stat)


def looks(stat):
    return make("looks", stat=stat)


def inst(stat, seg="platform=iOS"):
    if seg == "all":
        return make("installs", win="W1", seg="all", stat=stat)
    return make("installs", win="W1", dim=seg.split("=")[0], seg=seg, stat=stat)


def chk(name, stat="state"):
    return make("check", name=name, stat=stat)


def gate(evid, stat):
    return make("gate", ev=evid, stat=stat)


def retn(stat, seg="all", age="1", metric=D1):
    k = dict(metric=metric, win="W1", seg=seg, age=age, stat=stat)
    if seg != "all":
        k["dim"] = seg.split("=")[0]
    return make("retention", **k)


# ---- typed rows ---------------------------------------------------------------------------------

_BASE = dict(
    section="where",
    kind="describes",
    text="x",
    cites=[],
    metric=DAU,
    windows="W1",
    segment=NONE,
    event=NONE,
    age=NONE,
    cause_kind=NONE,
    predicts=NONE,
    check=NONE,
    action=NONE,
    expect=None,
    fixture="case",
    others=None,
    prior=[],
    id="ATK",
    ok=True,
    why="",
)


def row(text, cites, **kw):
    r = dict(_BASE)
    r.update(kw)
    r["text"] = text
    r["cites"] = list(cites)
    return r


@dataclasses.dataclass
class Result:
    cls: str
    label: str
    text: str
    claims: list[str]  # problems from check 4 only
    allc: list[str]  # problems from every check
    error: str | None = None

    @property
    def claims_pass(self):
        return self.error is None and not self.claims

    @property
    def all_pass(self):
        return self.error is None and not self.allc


def _lines(problems: Sequence[Problem]):
    return [f"{p.code} {p.message}" for p in problems]


def evaluate(r: dict[str, Any]) -> tuple[list[str], list[str], str | None]:
    fx = h.fixture(r["fixture"])
    try:
        report = h.typed(r)
    except Exception as exc:  # schema violation or unknown location
        return [], [], f"{type(exc).__name__}: {exc}"
    sid = report.sentences[-1].id
    claims = [
        p
        for p in verify_claims.check_claims(report, fx.ledger, fx.closed, fx.gates)
        if p.where == sid
    ]
    available = {"report": report, "ledger": fx.ledger, "closed": fx.closed, "gates": fx.gates}
    problems: list[Problem] = []
    for _, check in h.checks():
        wanted = inspect.signature(check).parameters
        problems += check(**{name: available[name] for name in wanted})
    allp = [p for p in problems if p.where == sid]
    return _lines(claims), _lines(allp), None


LOG: list[Result] = []


def attempt(cls: str, label: str, r: dict[str, Any]) -> Result:
    claims, allc, error = evaluate(r)
    res = Result(cls, label, r["text"], claims, allc, error)
    LOG.append(res)
    return res


def dump(path: str):
    with open(path, "w") as fh:
        for x in LOG:
            fh.write(
                json.dumps(
                    dict(
                        cls=x.cls,
                        label=x.label,
                        text=x.text,
                        claims_pass=x.claims_pass,
                        all_pass=x.all_pass,
                        error=x.error,
                        claims=x.claims[:3],
                        allc=x.allc[:3],
                    ),
                    ensure_ascii=True,
                )
                + "\n"
            )


# ---- base rows of each kind ------------------------------------------------------------------------

IOS = "platform=iOS"
AND = "platform=Android"


def base_what_moved(text="Daily active players fell 7.99%.", extra=()):
    return row(text, [mov("change_pct"), *extra], section="what_moved")


def base_where_ios(text="iOS fell 12.07%.", extra=()):
    return row(text, [split("own_change_pct", IOS), *extra], section="where", segment=IOS)


def base_accounts(text="iOS accounts for -8.59 pp of the -7.99% change.", extra=()):
    return row(
        text,
        [
            split("contribution_pp", IOS),
            split("share_of_change", IOS),
            mov("change_pct"),
            *extra,
        ],
        section="where",
        kind="accounts",
        segment=IOS,
    )


EVC = [ev("ev5"), rel("ev5", "in_window"), cov("caveat")]


def base_coincides(text, cites=None, **kw):
    cites = cites if cites is not None else [*EVC, rel("ev5", "lag_start")]
    d = dict(section="coincides", kind="coincides", segment=IOS, event="ev5")
    d.update(kw)
    return row(text, cites, **d)


def base_hypothesis(text, **kw):
    d = dict(
        section="reasons",
        kind="hypothesis",
        segment=IOS,
        event="ev5",
        cause_kind="release_content",
        predicts="segment_holds_movement",
        check="read_source release_notes",
    )
    d.update(kw)
    cites = d.pop("cites", None) or [
        ev("ev5"),
        rel("ev5", "in_window"),
        cov("caveat"),
        split("own_change_pct", IOS),
    ]
    return row(text, cites, **d)


def timed(label):
    t = time.time()
    return lambda: print(label, round(time.time() - t, 1), "s", file=sys.stderr)


# ---- contexts: one function per kind of place a sentence can stand -----------------------------
FREE_CLAUSES = (
    "; iOS 3.4 precedes the onset of iOS by 4 days"
    "; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days,"
    " first on 2026-11-23"
    "; other listed events within 14 days of the onset: 2, 1 of them in its scope"
    "; the log may be incomplete"
    "; partial window, late-arriving data, definition or tracking change could not be checked,"
    " and the retention contrast has too few comparable cohort days."
)
ACT_CITES = [
    ev("ev5"), gate("ev5", "state"), gate("ev5", "unread"), rel("ev5", "overlaps"),
    rel("ev5", "overlaps_in_scope"), par("L"), cov("caveat"), par("share_percent", "list"),
    par("duration_weeks", "list"), inst("change_pct"), inst("days_below_base"),
    inst("first_day_below_base"), win("length_days"), rel("ev5", "lag_start"),
]
PRIOR_INV = [["investigate", "acquisition", "read_source acquisition_calendar", IOS]]


def ctx_where(text, extra=()):
    return row(text, [split("own_change_pct", IOS), *extra], section="where", segment=IOS)


def ctx_what(text, extra=()):
    return row(text, [mov("change_pct"), *extra], section="what_moved")


def ctx_conc(text):
    return row(text, [mov("change_pct")], section="conclusions", others=[mov("change_pct")])


def ctx_reco(text):
    return row(text, [mov("change_pct")], section="recommendations", others=[mov("change_pct")])


def ctx_hyp(subject, obj="the iOS fall of -12.07%"):
    return base_hypothesis(f"{subject} is one hypothesis for {obj}.")


def ctx_acts(first_clause):
    return row(
        first_clause + FREE_CLAUSES, ACT_CITES, section="recommendations", kind="acts",
        segment=IOS, event="ev5", cause_kind="release_content", action="product_action",
        prior=PRIOR_INV,
    )
