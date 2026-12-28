"""D13: what a sentence about an event may say, and what its frames read from the ledger.

The rows of the rules that the case can type are in tests/data/rules/frames.json and are run by
test_rules.py, and the forms of the singling-out and absence lists are in tests/data/forms. Here
are the rules that those do not reach: how a sentence about an event begins, which frames follow
and how they are joined, each slot of a frame read against the entry it names (a lag, the six
figures of the filter, the series, the singular of `day`), the evidence level that F3 and F4 need,
the installs clause of F4, the kinds the frames bind, what makes a sentence a sentence about an
event, the name that the reader gives an event and every check reads the same, the words of the
check of words that the frames register or that stand outside them, and the frames of a product
action: the lag of its F3 clause read in its slots, each of its later clauses one frame or one
statement in its whole shape, no frame of the lag in a reason, and the gate that reads a frame as
the frames are read.
A sentence is built by hand on the case's ledger, with one entry changed where a rule reads it;
each case says one thing and asserts the phrase that starts its problem line.
"""

from __future__ import annotations

import functools
from typing import Any

import pytest

from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.draft import DraftReport, Sentence, closed_sets
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify import verify
from analyst_iv_diagnose.verify_binding import check_binding
from analyst_iv_diagnose.verify_claims import check_claims
from analyst_iv_diagnose.verify_gates import check_gates
from analyst_iv_diagnose.verify_reasons import check_reasons
from tests.case_data import edited, file_set
from tests.recipes import LedgerRecipe, Put, Where, apply
from tests.rules_harness import fixture, typed
from tests.test_log_pipeline import QUOTES, ask
from tests.test_reasons_step5 import FREE, HOLDOUT, REASONS, judged
from tests.test_verify_gates import gates_of
from tests.test_verify_gates import sentence as gated

M = "Daily active players"
IOS = "platform=iOS"
DESCRIPTION = "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update"


def relation(stat: str) -> str:
    return make("relation", metric=M, win="W1", seg=IOS, ev="ev5", stat=stat)


def candidates(stat: str) -> str:
    return make("candidates", win="W1", seg=IOS, stat=stat)


EVENT = make("event", ev="ev5", stat="description")
CAVEAT = make("coverage", stat="caveat")
# The cites of every event sentence, and those of the sentence that holds the filter of F4.
LAG = [EVENT, relation("in_window"), CAVEAT, relation("lag_start")]
FILTER = [
    *LAG,
    make("coverage", stat="events_listed"),
    make("parameters", name="L", stat="value"),
    *(candidates(s) for s in ("n_in_L", "n_window_scope", "n_days_at_least", "n_days_checked")),
]
NOT_READ = "the installs of the scope were not read"
STATEMENT = (
    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 "
    "days, first on 2026-11-23"
)
F4 = (
    "is one of {n} listed events, {k1} of them within {l} {ld} before the onset, {k2} of them in "
    "a scope that moved with the net change; the same filter names at least {k1b} of the listed "
    "events on {a} of the {b} {bd} of the two windows; {installs}; a cause that is not logged "
    "cannot be found"
)
FIGURES = {
    "n": 6, "k1": 2, "l": 14, "ld": "days", "k2": 1, "k1b": 2, "a": 11, "b": 14, "bd": "days",
    "installs": NOT_READ,
}  # fmt: skip


def filter_frame(**changes: Any) -> str:
    return F4.format(**(FIGURES | changes))


@functools.cache
def ledger(
    lag: int | None = 4, in_window: str = "yes", scope_moved: str = "yes", zero: int = 0
) -> Ledger:
    """The case's ledger with the relation of ev5 and iOS as these say (no lag at all for None),
    the relation of ev5 and the total at a lag of 9, and the number of listed events active on the
    onset day as `zero` says (0 in the case)."""
    case = fixture("case")
    total = make("relation", metric=M, win="W1", seg="all", ev="ev5", stat="lag_start")
    put = (
        Put(location=total, text="9", value=9.0),
        Put(location=relation("in_window"), text=in_window),
        Put(location=relation("scope_moved"), text=scope_moved),
        Put(location=candidates("n_on_onset_day"), text=str(zero), value=float(zero)),
    )
    if lag is not None:
        put += (Put(location=relation("lag_start"), text=str(lag), value=float(lag)),)
    gone = (Where(families=("relation",), seg=IOS, stats=("lag_start",)),) if lag is None else ()
    return apply(case.ledger, LedgerRecipe(put=put, remove=gone), windows=case.windows)


def sentence(text: str, cites: list[str], held: Ledger, **fields: Any) -> Sentence:
    ids = {entry.location: entry.id for entry in held}
    base: dict[str, Any] = {
        "section": "coincides",
        "kind": "coincides",
        "metric": M,
        "windows": "W1",
        "segment": IOS,
        "event": "ev5",
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    }
    return Sentence(id="S1", text=text, cites=tuple(ids[c] for c in cites), **{**base, **fields})


def binding(text: str, cites: list[str] = LAG, **fields: Any) -> list[str]:
    """The D13 lines that check 3 gives a sentence about ev5 and iOS (kind coincides unless the
    fields say another), on the ledger that `ledger` gives for the entries the fields change."""
    changes = {k: fields.pop(k) for k in ("lag", "in_window", "scope_moved") if k in fields}
    held = ledger(**changes)
    report = DraftReport(sentences=(sentence(text, cites, held, **fields),))
    found = check_binding(report, held, fixture("case").closed)
    return [f"{p.code} {p.message}" for p in found if p.code == "D13"]


def claims(text: str, cites: list[str] | None = None, **fields: Any) -> list[str]:
    """The lines that check 4 gives such a sentence, which cites the entries of the event unless it
    declares none."""
    held = ledger(**{k: fields.pop(k) for k in ("lag", "zero") if k in fields})
    if cites is None:
        cites = LAG if fields.get("event", "ev5") else LAG[1:]
    fx = fixture("case")
    report = DraftReport(sentences=(sentence(text, cites, held, **fields),))
    found = check_claims(report, held, fx.closed, fx.gates)
    return [f"{p.code} {p.message}" for p in found]


def refused(found: list[str], phrase: str) -> bool:
    return any(line.startswith(phrase) for line in found)


# --- how a sentence about an event begins, and which frames may follow -------------------------

CASES: dict[str, tuple[str, dict[str, Any], str | None]] = {
    # the start: the name, which `The` and the kind's noun may precede
    "the name": ("iOS 3.4 is dated 2026-11-19.", {}, None),
    "the kind's noun before the name": ("The release iOS 3.4 is dated 2026-11-19.", {}, None),
    "another noun before the name": ("The campaign iOS 3.4 is dated 2026-11-19.", {}, "D13 frame:"),
    "an article before the name": ("A release iOS 3.4 is dated 2026-11-19.", {}, "D13 frame:"),
    "another event's name": ("US Thanksgiving is dated 2026-11-26.", {}, "D13 frame:"),
    # the apposition: one, of the event's own words and the small words that join them
    "an apposition of its own words": (
        "iOS 3.4, a release with a new tutorial and an SDK update, is dated 2026-11-19.",
        {},
        None,
    ),
    "an apposition of other words": (
        "iOS 3.4, a popular update, is dated 2026-11-19.",
        {},
        "D13 frame apposition",
    ),
    "two appositions": ("iOS 3.4, a release, a tutorial, is dated 2026-11-19.", {}, "D13 frame:"),
    # F1 and F2, and how frames are joined
    "F1 of another date": ("iOS 3.4 is dated 2026-11-20.", {}, "D13 frame slot"),
    "F2": ("iOS 3.4 has scope platform=iOS.", {}, None),
    "F2 of another scope": ("iOS 3.4 has scope platform=Android.", {}, "D13 frame slot"),
    "frames joined by and": ("iOS 3.4 is dated 2026-11-19 and has scope platform=iOS.", {}, None),
    "frames joined by a comma": ("iOS 3.4 is dated 2026-11-19, has scope platform=iOS.", {}, None),
    "frames joined by a semicolon": (
        "iOS 3.4 is dated 2026-11-19; has scope platform=iOS.",
        {},
        None,
    ),
    "frames joined by but": (
        "iOS 3.4 is dated 2026-11-19 but has scope platform=iOS.",
        {},
        "D13 frame:",
    ),
    "a word after the last frame": ("iOS 3.4 is dated 2026-11-19 and fell.", {}, "D13 frame:"),
    "a frame of the lag with no figure": (
        "iOS 3.4 precedes the onset of iOS.",
        {},
        "D13 frame:",
    ),
    # F3 and its zero and negative forms, by the sign of the lag
    "F3": ("iOS 3.4 precedes the onset of iOS by 4 days.", {}, None),
    "F3 with another figure": (
        "iOS 3.4 precedes the onset of iOS by 5 days.",
        {},
        "D13 frame slot",
    ),
    "F3 of another series": (
        "iOS 3.4 precedes the onset of Android by 4 days.",
        {},
        "D13 frame slot",
    ),
    "F3 with no lag to read": (
        "iOS 3.4 precedes the onset of iOS by 4 days.",
        {"lag": None, "cites": [EVENT, relation("in_window"), CAVEAT]},
        "D13 frame slot",
    ),
    "F3 of the total when no segment is declared": (
        "iOS 3.4 precedes the onset of the total by 9 days.",
        {"segment": None},
        None,
    ),
    "F3 of the total": (
        "iOS 3.4 precedes the onset of the total by 4 days.",
        {},
        "D13 frame slot",
    ),
    "F3 at a lag of 1": ("iOS 3.4 precedes the onset of iOS by 1 day.", {"lag": 1}, None),
    "F3 at a lag of 1, days": (
        "iOS 3.4 precedes the onset of iOS by 1 days.",
        {"lag": 1},
        "D13 frame day",
    ),
    "F3 at a lag of 4, day": (
        "iOS 3.4 precedes the onset of iOS by 4 day.",
        {},
        "D13 frame day",
    ),
    "F3 at a lag of 0": (
        "iOS 3.4 precedes the onset of iOS by 0 days.",
        {"lag": 0},
        "D13 frame F3",
    ),
    "the onset day at a lag of 0": ("iOS 3.4 is dated on the onset day of iOS.", {"lag": 0}, None),
    "the onset day at a lag below 0": (
        "iOS 3.4 is dated on the onset day of iOS.",
        {"lag": -2},
        "D13 frame F3",
    ),
    "the onset day at a lag of 4": (
        "iOS 3.4 is dated on the onset day of iOS.",
        {},
        "D13 frame F3",
    ),
    "F3 at a lag below 0": (
        "iOS 3.4 precedes the onset of iOS by 2 days.",
        {"lag": -2},
        "D13 frame F3",
    ),
    "F6 at a lag below 0": (
        "iOS 3.4 is dated 2026-11-19, 2 days after the onset of iOS.",
        {"lag": -2},
        None,
    ),
    "F6 at a lag of 0": (
        "iOS 3.4 is dated 2026-11-19, 0 days after the onset of iOS.",
        {"lag": 0},
        "D13 frame F6",
    ),
    "F6 at a lag of 4": (
        "iOS 3.4 is dated 2026-11-19, 4 days after the onset of iOS.",
        {},
        "D13 frame F6",
    ),
    # F3 and F4 need the evidence level 1; F6 does not
    "F3 of an event that is not in the window": (
        "iOS 3.4 precedes the onset of iOS by 4 days.",
        {"in_window": "no"},
        "D13 not in window",
    ),
    "F3 of a scope that did not move": (
        "iOS 3.4 precedes the onset of iOS by 4 days.",
        {"scope_moved": "no"},
        "D13 not in window",
    ),
    "F4 of an event that is not in the window": (
        f"iOS 3.4 {filter_frame()}.",
        {"in_window": "no", "cites": FILTER},
        "D13 not in window",
    ),
    "F4 of a scope that did not move": (
        f"iOS 3.4 {filter_frame()}.",
        {"scope_moved": "no", "cites": FILTER},
        "D13 not in window",
    ),
    "F1 of an event that is not in the window": (
        "iOS 3.4 is dated 2026-11-19.",
        {"in_window": "no", "scope_moved": "no"},
        None,
    ),
    "F6 of an event that is not in the window": (
        "iOS 3.4 is dated 2026-11-19, 2 days after the onset of iOS.",
        {"lag": -2, "in_window": "no"},
        None,
    ),
    # F4: each slot is the entry it names, the installs clause is one of three
    "F4": (f"iOS 3.4 {filter_frame()}.", {"cites": FILTER}, None),
    "F4 with the daily installs not read": (
        f"iOS 3.4 {filter_frame(installs='the daily installs of the scope were not read')}.",
        {"cites": FILTER},
        None,
    ),
    "F4 with an installs statement": (
        f"iOS 3.4 {filter_frame(installs=STATEMENT)}.",
        {"cites": FILTER},
        None,
    ),
    "F4 with an installs statement that rose": (
        "iOS 3.4 "
        + filter_frame(installs=STATEMENT.replace("fell", "rose").replace("below", "above"))
        + ".",
        {"cites": FILTER},
        None,
    ),
    "F4 with another clause for the installs": (
        f"iOS 3.4 {filter_frame(installs='the installs were fine')}.",
        {"cites": FILTER},
        "D13 installs clause",
    ),
    "F4 with an installs statement that falls and is above": (
        f"iOS 3.4 {filter_frame(installs=STATEMENT.replace('below', 'above'))}.",
        {"cites": FILTER},
        "D13 installs clause",
    ),
    "F4 without a clause for the installs": (
        f"iOS 3.4 {filter_frame().replace(NOT_READ + '; ', '')}.",
        {"cites": FILTER},
        "D13 installs clause",
    ),
    "F4 without its last words": (
        f"iOS 3.4 {filter_frame().replace('; a cause that is not logged cannot be found', '')}.",
        {"cites": FILTER},
        "D13 frame:",
    ),
}


@pytest.mark.parametrize("name", CASES)
def test_a_sentence_about_an_event_is_read_frame_by_frame(name: str) -> None:
    text, fields, phrase = CASES[name]

    found = binding(text, **fields)

    if phrase is None:
        assert found == []
    else:
        assert refused(found, phrase)


@pytest.mark.parametrize(
    ("changes", "phrase"),
    [
        ({"n": 7}, "D13 frame slot"),  # coverage.events_listed
        ({"k1": 3}, "D13 frame slot"),  # candidates.n_in_L
        ({"l": 7}, "D13 frame slot"),  # parameters.L
        ({"k2": 2}, "D13 frame slot"),  # candidates.n_window_scope
        ({"k1b": 3}, "D13 frame slot"),  # the K1 that `at least` repeats
        ({"a": 12}, "D13 frame slot"),  # candidates.n_days_at_least
        ({"b": 13}, "D13 frame slot"),  # candidates.n_days_checked
        ({"ld": "day"}, "D13 frame day"),
        ({"bd": "day"}, "D13 frame day"),
    ],
    ids=["N", "K1", "L", "K2", "K1 again", "A", "B", "day after L", "day after B"],
)
def test_each_figure_of_the_filter_is_the_entry_it_names(
    changes: dict[str, Any], phrase: str
) -> None:
    found = binding(f"iOS 3.4 {filter_frame(**changes)}.", cites=FILTER)

    assert refused(found, phrase)


# --- which sentences are read this way ---------------------------------------------------------


@pytest.mark.parametrize(
    ("kind", "section", "is_read"),
    [
        ("coincides", "coincides", True),
        ("describes", "coincides", True),
        ("accounts", "where", False),
        ("hypothesis", "reasons", False),
        ("acts", "recommendations", False),
    ],
)
def test_the_frames_bind_the_kinds_describes_and_coincides_only(
    kind: str, section: str, is_read: bool
) -> None:
    found = binding("iOS 3.4 shipped as the iOS fall began.", kind=kind, section=section)

    assert refused(found, "D13 frame:") is is_read


@pytest.mark.parametrize(
    ("fields", "cites", "is_about_an_event"),
    [
        ({}, LAG, True),  # it declares an event and cites its entries
        ({"event": None}, [EVENT], True),  # it cites an event entry and declares none
        ({"event": "ev5"}, [relation("lag_start")], True),  # it declares one, cites no entry of it
        ({"event": None}, [relation("lag_start")], False),  # no event, no entry, no name
    ],
    ids=["declares and cites", "cites only", "declares only", "neither"],
)
def test_a_sentence_is_about_an_event_when_it_declares_one_or_cites_its_entry(
    fields: dict[str, Any], cites: list[str], is_about_an_event: bool
) -> None:
    found = binding("iOS fell 12.07%.", cites, **fields)

    assert refused(found, "D13 frame:") is is_about_an_event


def test_a_sentence_that_writes_the_name_of_an_event_is_about_it() -> None:
    found = binding("iOS 3.4 fell 12.07%.", [relation("lag_start")], event=None)

    assert refused(found, "D13 frame:")


# --- the name of an event is the reader's in the ledger and in every check ---------------------

ZETA = "2026-11-19,,release,platform=iOS,,Zeta build 7"
# (the rows added to the log of the case, the event the sentence is about, the name it begins with,
# the phrase of the problem it gives or None for no problem). The rows are ev7 and ev8.
NAMES = {
    "equal names": ([f"{ZETA}: a", f"{ZETA}: b"], "ev8", "Zeta build 7", None),
    "a name that begins another name, first": (
        [f"{ZETA}: a", f"{ZETA}.1: b"], "ev8", "Zeta build 7.1", None,
    ),
    "a name that begins another name, last": (
        [f"{ZETA}.1: a", f"{ZETA}: b"], "ev8", "Zeta build 7", None,
    ),
    "the name that is longer, written for the event of the shorter": (
        [f"{ZETA}: a", f"{ZETA}.1: b"], "ev7", "Zeta build 7.1",
        "D5 text names an event that is not the declared one: ev8",
    ),
    "a time of day in the name": (
        ["2026-11-19,,release,platform=iOS,,Hotfix 02:00-04:00 maintenance: DB migration"],
        "ev7", "Hotfix 02", None,
    ),
    "a colon with no space after it in the name": (
        ["2026-11-19,,release,platform=iOS,,Hotfix v3:beta rollout"], "ev7", "Hotfix v3", None,
    ),
    "a line break in the name": (
        ['2026-11-19,,release,platform=iOS,,"Stage 4\nhotfix: canary group"'],
        "ev7", "Stage 4 hotfix", None,
    ),
}  # fmt: skip


@pytest.mark.parametrize("name", NAMES)
def test_a_sentence_begins_with_the_name_the_reader_gave_its_event(name: str, tmp_path) -> None:
    rows, ev, written, phrase = NAMES[name]
    files = edited(
        file_set("A"),
        "changelog",
        lambda text: "".join([text.rstrip(), "\n", *(f"{row}\n" for row in rows)]),
        tmp_path,
    )
    run = prepare(ask(files), QUOTES)
    assert run.gates is not None and run.header is not None
    held = run.ledger
    lag = make("relation", metric=M, win="W1", seg=IOS, ev=ev, stat="lag_start")
    cites = [
        make("event", ev=ev, stat="description"),
        make("relation", metric=M, win="W1", seg=IOS, ev=ev, stat="in_window"),
        CAVEAT,
        lag,
    ]
    days = next(entry.text for entry in held if entry.location == lag)
    text = f"{written} precedes the onset of iOS by {days} days."
    report = DraftReport(sentences=(sentence(text, cites, held, event=ev),))
    closed = closed_sets(held, run.header, run.gates, has_brief=True)

    found = [f"{p.code} {p.message}" for p in verify(report, held, run.gates, closed)]

    if phrase is None:
        assert found == []
    else:
        assert refused(found, phrase)


# --- the words that the frames register, and the words that stand outside them -----------------

WHERE = {"event": None, "section": "where", "kind": "describes"}
# (text, fields, the phrase of the line the words give, or None for no such line)
SAID: dict[str, tuple[str, dict[str, Any], str | None]] = {
    "F6 registers after": (
        "iOS 3.4 is dated 2026-11-19, 2 days after the onset of iOS.",
        {"lag": -2},
        None,
    ),
    "after outside F6": (
        "iOS 3.4 is dated 2026-11-19 after the onset of iOS.",
        {},
        "D6 time word",
    ),
    "F3 registers precedes": ("iOS 3.4 precedes the onset of iOS by 4 days.", {}, None),
    "precedes outside F3": ("iOS 3.4 precedes the fall of iOS.", {}, "D13 frame word"),
    "F4 registers is one of and its last words": (
        f"iOS 3.4 {filter_frame()}.",
        {"cites": FILTER},
        None,
    ),
    "is one of outside F4": ("iOS 3.4 is one of the releases.", {}, "D13 frame word"),
    "F3 in a sentence about no event": (
        "iOS fell 12.07% and precedes the onset of iOS by 4 days.",
        WHERE,
        "D13 frame word",
    ),
    "the last words of F4 outside F4": (
        "iOS fell 12.07%; a cause that is not logged cannot be found.",
        WHERE,
        "D14 causal",
    ),
}


@pytest.mark.parametrize("name", SAID)
def test_a_frame_registers_the_words_it_holds_and_no_other_sentence_may_write_them(
    name: str,
) -> None:
    text, fields, phrase = SAID[name]

    found = claims(text, **fields)

    if phrase is None:
        assert found == []
    else:
        assert refused(found, phrase)


@pytest.mark.parametrize(
    "word", ["coincides with", "coincide with", "is consistent with", "is one of", "precedes"]
)
def test_a_coincidence_word_stands_in_the_frames_or_in_kind_accounts_only(word: str) -> None:
    text = f"iOS {word} -8.59 pp of the -7.99% change."
    cites = [make("split", metric=M, win="W1", dim="platform", seg=IOS, stat="share_of_change")]

    describes = claims(text, cites, **WHERE)
    accounts = claims(text, cites, **{**WHERE, "kind": "accounts"})

    assert refused(describes, "D13 frame word")
    assert not refused(accounts, "D13 frame word")


@pytest.mark.parametrize(
    ("text", "fields", "is_refused"),
    [
        ("iOS is the only platform that fell.", WHERE, False),
        ("iOS is the only platform that fell.", {**WHERE, "event": "ev5"}, True),
        ("The only change is iOS.", WHERE, True),
        ("The change is only iOS.", WHERE, False),
        ("The release is single.", WHERE, False),
        ("The release is single.", {**WHERE, "event": "ev5"}, True),
        ("The release is single.", {**WHERE, "event": "ev5", "cites": LAG[1:]}, True),
        ("The release is single.", {**WHERE, "cites": [EVENT]}, True),
    ],
    ids=[
        "an enumeration",
        "an enumeration about an event",
        "the only, elsewhere",
        "only, elsewhere",
        "single, elsewhere",
        "single, about an event",
        "single, an event declared and no entry cited",
        "single, an entry cited and no event declared",
    ],
)
def test_a_singling_out_word_is_refused_in_a_sentence_about_an_event_and_the_only_elsewhere(
    text: str, fields: dict[str, Any], is_refused: bool
) -> None:
    found = claims(text, **fields)

    assert refused(found, "D13 singling-out word") is is_refused


def test_a_word_that_the_cited_event_writes_itself_is_not_a_singling_out_word() -> None:
    case = fixture("case")
    own = DESCRIPTION.replace("new tutorial", "single sign-on")
    held = apply(
        case.ledger, LedgerRecipe(put=(Put(location=EVENT, text=own),)), windows=case.windows
    )
    text = "iOS 3.4, a release with single sign-on, is dated 2026-11-19."
    report = DraftReport(sentences=(sentence(text, LAG, held),))

    found = [*check_claims(report, held, case.closed, case.gates)]
    found += check_binding(report, held, case.closed)

    assert [p for p in found if p.code == "D13"] == []


@pytest.mark.parametrize(
    ("zero", "is_refused"), [(0, False), (1, True)], ids=["it reads 0", "it reads 1"]
)
def test_an_absence_form_is_refused_unless_the_cited_count_of_the_onset_day_reads_zero(
    zero: int, is_refused: bool
) -> None:
    text = "No listed event is dated on 2026-11-23, the onset of iOS daily active players."
    onset = make("range", metric=M, win="W1", seg=IOS, stat="onset")

    found = claims(text, [candidates("n_on_onset_day"), onset, CAVEAT], zero=zero, **WHERE)

    assert refused(found, "D13 absence form") is is_refused


# --- the frames of a product action and of a reason, and the gate that reads them -------------

F3 = "iOS 3.4 precedes the onset of iOS by 4 days"
LAG_CITE = relation("lag_start")
NO_CLAUSE = "D16 free text: a clause that is no frame or statement"
REASON = next(row for row in REASONS if row["id"] == "D15" and row["ok"])
TYPED_F3 = {
    "text": HOLDOUT["text"].replace("; other", f"; {F3}; other", 1),
    "cites": [*HOLDOUT["cites"], LAG_CITE],
}


def in_free_text(old: str, new: str) -> dict[str, Any]:
    return {"text": FREE["text"].replace(old, new, 1)}


@pytest.mark.parametrize(
    ("row", "changes", "why"),
    [
        pytest.param(
            FREE,
            in_free_text("by 4 days", "by 2 days"),
            "D13 frame slot",
            id="a-lag-of-another-figure",
        ),
        pytest.param(
            FREE,
            in_free_text("by 4 days", "by 4 day"),
            "D13 frame day",
            id="day-after-a-figure-above-1",
        ),
        pytest.param(
            FREE,
            in_free_text("onset of iOS by", "onset of the total by"),
            "D13 frame slot: the series",
            id="another-series",
        ),
        pytest.param(
            FREE,
            {"cites": [cite for cite in FREE["cites"] if cite != LAG_CITE]},
            "D16 free text: the lag is not cited",
            id="the-lag-is-not-cited",
        ),
        pytest.param(
            FREE,
            in_free_text(
                "precedes the onset of iOS by 4 days", "PRECEDES  THE\u00a0ONSET OF iOS BY 4 DAYS"
            ),
            None,
            id="read-in-any-case-and-any-white-space",
        ),
        pytest.param(HOLDOUT, TYPED_F3, None, id="in-a-typed-test"),
        pytest.param(
            HOLDOUT,
            {**TYPED_F3, "text": TYPED_F3["text"].replace("by 4 days", "by 2 days")},
            "D13 frame slot",
            id="in-a-typed-test-another-figure",
        ),
    ],
)
def test_the_lag_clause_of_an_action_is_read_in_its_slots_as_a_sentence_about_an_event_is(
    row: dict[str, Any], changes: dict[str, Any], why: str | None
) -> None:
    assert judged(row, changes, why) is None


def test_the_lag_clause_of_an_action_at_a_lag_of_0_is_the_onset_day_form() -> None:
    made = fixture("noretention")
    zero = Put(location=LAG_CITE, text="0", value=0.0)
    held = apply(made.ledger, LedgerRecipe(put=(zero,)), windows=made.windows)
    text = FREE["text"].replace(F3, "iOS 3.4 is dated on the onset day of iOS")
    report = typed({**FREE, "text": text})

    found = check_reasons(report, held, made.closed, made.gates)

    assert [p for p in found if p.where == report.sentences[-1].id] == []


@pytest.mark.parametrize(
    ("row", "changes", "why"),
    [
        pytest.param(
            FREE,
            in_free_text("; the log", f"; {STATEMENT} and players hate it; the log"),
            NO_CLAUSE,
            id="a-story-after-the-installs",
        ),
        pytest.param(
            HOLDOUT,
            {
                "text": HOLDOUT["text"].replace(
                    "2, 1 of them in its scope",
                    "2, 1 of them in its scope and the tutorial annoys new players",
                )
            },
            "D16 typed test: a clause that is no frame or statement",
            id="a-story-after-the-counts-of-a-typed-test",
        ),
    ],
)
def test_every_clause_after_the_first_of_an_action_is_one_frame_or_statement_in_its_whole_shape(
    row: dict[str, Any], changes: dict[str, Any], why: str
) -> None:
    assert judged(row, changes, why) is None


@pytest.mark.parametrize(
    "frame",
    ["precedes the onset of iOS by 4 days", "IS DATED ON THE\u00a0ONSET DAY OF iOS"],
    ids=["the-lag-before-the-onset", "the-onset-day-in-capitals-and-a-no-break-space"],
)
def test_a_reason_has_no_frame_of_the_lag(frame: str) -> None:
    text = f"A tutorial change that {frame} is one hypothesis for the iOS fall of -12.07%."

    assert judged(REASON, {"text": text}, "D15 frame in a reason") is None


@pytest.mark.parametrize(
    "text",
    [
        "iOS 3.4 PRECEDES\u00a0THE ONSET OF iOS by 4 days.",
        "iOS 3.4 IS ONE\u00a0OF 6 listed events.",
    ],
    ids=["f3-in-capitals-and-a-no-break-space", "f4-in-capitals-and-a-no-break-space"],
)
def test_an_event_frame_is_found_in_any_case_and_any_white_space_when_the_move_is_asked_for(
    text: str,
) -> None:
    made = fixture("case")
    held = gated(text, [EVENT], made.ledger, section="where", event="ev5")

    found = check_gates(DraftReport(sentences=(held,)), made.ledger, gates_of(position="within"))

    assert any(p.message.startswith("event frame needs beyond_all") for p in found)
