"""What the report prints of a draft: the eight sections of the model's sentences, each in its
place; the sentence line and the lines of the entries it cites; the fit line under a hypothesis; the
sentences that were dropped, by code and place; the sentences and the closed sets in the JSON; the
closed sets in the Mapping block; and text of a model that cannot make structure or stand for a
printed line.

The case is the fixture of the rules (a ledger, gates and closed sets built by the real code), and a
Diagnosis is built by hand around it: the sentences are typed here and the verifier does not run.
The entries a sentence cites are found by where they stand in the ledger, never by their id, and
every expected line is typed. Nothing here needs a network, a key or a model.
"""

import json
import unicodedata
from dataclasses import replace

import pytest

from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Dropped, Expect, Sentence
from analyst_iv_diagnose.gates import EventGate, blockers_printed
from analyst_iv_diagnose.hypotheses import Fit
from analyst_iv_diagnose.ledger import Fact
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.report import Diagnosis, missing_blockers, render_json, render_markdown
from analyst_iv_diagnose.tables import (
    blocker_line,
    free_text_notice,
    mapping_block,
    support_line,
)
from tests.rules_harness import fixture, id_of
from tests.test_report import (
    BLANK_LOOKING,
    HOSTILE,
    INVISIBLE,
    headings,
    section,
    shape,
)

METRIC = "Daily active players"
IOS = "platform=iOS"
SHARE_LABEL = "Daily active players, platform=iOS, current against base, share of change (percent)"
BASELINE = [
    "# Analyst's IV diagnosis: Daily active players",
    "## Mapping",
    "## Data checks",
    "## Parameters",
    "## Premise",
    "## What moved",
    "## Outside the usual range?",
    "## Where",
    "## Retention",
    "## Installs",
    "## What coincides",
    "## Not shown",
    "## Provenance",
]
KIND_OF = {"coincides": "coincides", "reasons": "hypothesis", "recommendations": "acts"}
# The typed fields that a kept sentence of these sections always has.
TYPED = {
    "reasons": {"cause_kind": "release_content", "check": "rollback"},
    "recommendations": {"action": "monitor"},
}

# ----------------------------------------------------------------------------- builders


@pytest.fixture(scope="module")
def case():
    """The case's ledger, gates and closed sets in a run that drafted and replayed its answers."""
    made = fixture("case")
    return Diagnosis(
        header=made.header,
        records=(),
        ledger=made.ledger,
        computed=None,
        gates=made.gates,
        closed=made.closed,
        kept=None,
        dropped=(),
        questions=(),
        logs=(),
        parameters=PARAMETERS,
        no_model=False,
        replay_origin="hand-written",
    )


@pytest.fixture(scope="module")
def at(case):
    """The ids of the entries that the tests cite, found by where each stands in the ledger."""

    def find(kind, **keys):
        return id_of(case.ledger, make(kind, **keys))

    split = {"metric": METRIC, "win": "W1", "dim": "platform", "seg": IOS}
    crossed = {"metric": METRIC, "win": "W1", "dim": "(crossed)", "seg": "platform=iOS;country=US"}
    one = {"metric": METRIC, "win": "W1", "seg": "all"}
    return {
        "change": find("movement", **one, stat="change_pct"),
        "position": find("range", **one, stat="position"),
        "share": find("split", **split, stat="share_of_change"),
        "base": find("split", **split, stat="share_base"),
        "own": find("split", **split, stat="own_change_pct"),
        "crossed": find("split", **crossed, stat="share_of_change"),
        "dates": find("window", win="W1", stat="dates"),
        "basis": find("window", win="W1", stat="basis"),
        "unchecked": find("check", name="(all)", stat="n_not_checkable"),
        "agrees": find("premise", stat="size_agrees"),
    }


def say(number, section_name, text, *cites, kind=None, **typed):
    """A sentence of the draft: every typed field unused but those that `typed` gives."""
    fields = dict.fromkeys(
        ("metric", "windows", "segment", "event", "age", "cause_kind", "predicts", "check")
    )
    fields |= {"expect": None, "action": None, **typed}
    return Sentence(
        id=f"S{number}",
        section=section_name,
        text=text,
        cites=cites,
        kind=kind or KIND_OF.get(section_name, "describes"),
        **fields,
    )


def hypothesis(number, segment, predicts, *cites, **typed):
    """A hypothesis of a release; its cause kind and its check are those of every test unless
    `typed` gives others."""
    fields = {"cause_kind": "release_content", "check": "rollback", **typed}
    return say(
        number,
        "reasons",
        "A release could hold it.",
        *cites,
        segment=segment,
        predicts=predicts,
        **fields,
    )


def printed(case, *sentences, **changes):
    """The report of the case with these sentences as the draft that was kept."""
    return render_markdown(replace(case, kept=DraftReport(sentences=sentences), **changes))


def lines_of(markdown):
    return markdown.split("\n")


# ----------------------------------------------------------------------------- sections


@pytest.mark.parametrize(
    ("name", "title", "after"),
    [
        pytest.param("premise", "Premise", None, id="premise"),
        pytest.param("what_moved", "What moved", None, id="what-moved"),
        pytest.param("range", "Outside the usual range?", None, id="range"),
        pytest.param("where", "Where", None, id="where"),
        pytest.param("coincides", "What coincides", None, id="coincides"),
        pytest.param("reasons", "Reasons", "What coincides", id="reasons"),
        pytest.param("conclusions", "Conclusions", "What coincides", id="conclusions"),
        pytest.param("recommendations", "Recommendations", "What coincides", id="recommendations"),
    ],
)
def test_a_sentence_is_printed_in_its_own_section_after_the_tables_of_that_section(
    case, name, title, after
):
    plain = render_markdown(case)
    sentence = say(1, name, "A sentence.", **TYPED.get(name, {}))
    head = f"- S1 ({sentence.kind}): A sentence."

    markdown = printed(case, sentence)

    expected = list(BASELINE)
    if after is not None:  # no table writes this section: its heading is new
        expected.insert(expected.index(f"## {after}") + 1, f"## {title}")
    assert headings(markdown) == expected
    tables = section(plain, title) if after is None else []
    start = len(tables) + bool(tables)  # the tables, a blank line, then the sentence
    assert section(markdown, title)[:start] == [*tables, *([""] if tables else [])]
    assert section(markdown, title)[start] == head
    assert lines_of(markdown).count(head) == 1


def test_every_section_of_the_draft_prints_its_sentences_and_the_entries_they_cite(case, at):
    plain = render_markdown(case)
    kept = (
        say(1, "premise", "The brief and the change agree.", at["agrees"], at["agrees"]),
        say(2, "what_moved", "The change is -7.99%.", at["change"]),
        say(3, "range", "The change is beyond all earlier changes.", at["position"]),
        say(
            4,
            "where",
            "The *iOS* share of the change is 107.5%.",
            at["share"],
            at["base"],
            kind="accounts",
            segment=IOS,
        ),
        say(5, "coincides", "ev1 is dated 2026-11-23.", at["dates"], segment=IOS, event="ev1"),
        say(6, "reasons", "A release could hold it.", at["share"], **TYPED["reasons"]),
        say(7, "conclusions", "One week is read against one week.", at["basis"]),
        say(8, "recommendations", "Give the change log.", at["unchecked"], action="provide_data"),
    )

    markdown = printed(case, *kept)

    coincides = BASELINE.index("## What coincides") + 1
    assert headings(markdown) == [
        *BASELINE[:coincides],
        "## Reasons",
        "## Conclusions",
        "## Recommendations",
        *BASELINE[coincides:],
    ]
    assert section(markdown, "Premise") == [
        *section(plain, "Premise"),
        "",
        "- S1 (describes): The brief and the change agree.",
        f"  - {at['agrees']} [computed] size agrees: yes: the brief's 8% and the computed -7.99% "
        "agree at the brief's rounding",
    ]
    assert section(markdown, "What moved") == [
        *section(plain, "What moved"),
        "",
        "- S2 (describes): The change is -7.99%.",
        f"  - {at['change']} [computed] Daily active players, current against base, change pct "
        "(percent): -7.99",
    ]
    assert section(markdown, "Outside the usual range?") == [
        *section(plain, "Outside the usual range?"),
        "",
        "- S3 (describes): The change is beyond all earlier changes.",
        f"  - {at['position']} [computed] Daily active players, current against base, position: "
        "beyond_all",
    ]
    assert section(markdown, "Where") == [
        *section(plain, "Where"),
        "",
        r"- S4 (accounts, platform=iOS): The \*iOS\* share of the change is 107.5%.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
        f"  - {at['base']} [computed] Daily active players, platform=iOS, current against base, "
        "share base (percent): 71.2",  # S4 cites each entry once, in order
    ]
    assert section(markdown, "What coincides") == [
        *section(plain, "What coincides"),
        "",
        "- S5 (coincides, platform=iOS, ev1): ev1 is dated 2026-11-23.",
        f"  - {at['dates']} [computed] current against base, dates: base 2026-11-16..2026-11-22 "
        "(2026-W47); current 2026-11-23..2026-11-29 (2026-W48)",
    ]
    assert section(markdown, "Reasons")[:2] == [
        "- S6 (hypothesis): A release could hold it.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
    ]
    assert section(markdown, "Conclusions") == [
        "- S7 (describes): One week is read against one week.",
        f"  - {at['basis']} [computed] current against base, basis: week_over_week",
    ]
    assert section(markdown, "Recommendations") == [
        "- S8 (acts): Give the change log.",
        f"  - {at['unchecked']} [computed] (all), n not checkable (number): 3",
    ]


@pytest.mark.parametrize(
    ("label", "text", "shown"),
    [
        pytest.param("", "x" * 300, "x" * 300, id="300-characters-are-whole"),
        pytest.param("", "x" * 301, "x" * 300 + "...", id="301-are-cut"),
        pytest.param("a label", "y" * 300, "a label: " + "y" * 291 + "...", id="the-label-counts"),
    ],
)
def test_the_text_of_a_cited_entry_is_cut_at_300_characters(case, label, text, shown):
    fact = Fact(label=label, text=text, file="brief.md", location="paragraph 9", trust="parsed")
    ledger = case.ledger.extended([fact])
    cited = id_of(ledger, "paragraph 9")

    markdown = printed(replace(case, ledger=ledger), say(1, "conclusions", "A sentence.", cited))

    assert section(markdown, "Conclusions")[1] == f"  - {cited} [parsed] {shown}"


def test_recommendations_come_in_the_order_of_their_actions_and_in_answer_order_within_one(case):
    answered = [
        "product_action",
        "investigate",
        "provide_data",
        "monitor",
        "investigate",
        "run_check",
        "fix_tracking",
        "rerun_when_complete",
    ]
    kept = [say(n, "recommendations", f"Do {a}.", action=a) for n, a in enumerate(answered, 1)]

    markdown = printed(case, *kept)

    assert [line for line in section(markdown, "Recommendations") if line] == [
        *(
            f"- S{n} (acts): Do {action}."
            for n, action in (
                (3, "provide_data"),
                (8, "rerun_when_complete"),
                (7, "fix_tracking"),
                (4, "monitor"),
                (2, "investigate"),
                (5, "investigate"),
                (6, "run_check"),
                (1, "product_action"),
            )
        ),
        f"  {free_text_notice()}",  # the free-text action alone is followed by the notice
    ]


def test_a_sentence_that_cites_what_the_ledger_lacks_is_not_printed_without_its_cites(case):
    with pytest.raises(KeyError, match="E99999"):
        printed(case, say(1, "conclusions", "A sentence.", "E99999"))


# ----------------------------------------------------------------------------- the fit line


@pytest.mark.parametrize(
    ("segment", "predicts", "fit"),
    [
        pytest.param(
            IOS,
            "segment_holds_movement",
            "same sign, size not read (predicted by any cause confined to platform=iOS); "
            "entries read: {share}, {base}",
            id="a-segment-whose-share-is-above-its-share-of-the-base",
        ),
        pytest.param(
            "platform=Android",
            "segment_holds_movement",
            "cannot_say (the scope's share was not read); entries read: none",
            id="a-segment-whose-share-is-withheld",
        ),
        pytest.param(
            "platform=iOS;country=US",
            "segment_holds_movement",
            "cannot_say (the scope's share was not read); entries read: {crossed}",
            id="a-crossed-cell-has-no-share-of-the-base",
        ),
        pytest.param(
            IOS,
            "new_players_move_with_movement",
            "cannot_say (new players were not read); entries read: none",
            id="a-prediction-that-needs-entries-that-are-not-written",
        ),
        pytest.param(
            IOS,
            None,
            "cannot_say (a test needs client and server counts; break location by install day); "
            "entries read: none",
            id="a-hypothesis-with-no-prediction-can-say-nothing",
        ),
    ],
)
def test_a_hypothesis_has_its_fit_line_after_the_entries_it_cites(case, at, segment, predicts, fit):
    kept = hypothesis(1, segment, predicts, at["share"])

    reasons = section(printed(case, kept), "Reasons")

    assert reasons == [
        f"- S1 (hypothesis, {segment}): A release could hold it.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
        f"  - fit: release_content, {predicts or 'none'}: {fit.format(**at)}; check: rollback",
    ]


def test_the_fit_of_a_sentence_about_an_event_is_the_fit_of_its_gate(case, at):
    read = Fit(
        predicts="rate_moves_with_movement",
        state="does_not_fit",
        unread=None,
        reads=(at["own"],),
        scope=IOS,
        detail="the point estimate of platform=a|b has the opposite sign",
    )
    gate = EventGate(
        ev="ev1",
        conditions=(),
        state="open",
        open=True,
        rivals=(),
        fits=(read,),
        unread=(),
        line="",
    )
    kept = (
        hypothesis(1, None, "rate_moves_with_movement", event="ev1"),
        hypothesis(2, None, None, event="ev1"),
    )

    held = replace(case.gates, events=(gate, *case.gates.events[1:]))  # ev1 is the hand-made one

    reasons = section(printed(case, *kept, gates=held), "Reasons")

    assert reasons == [
        "- S1 (hypothesis, ev1): A release could hold it.",
        r"  - fit: release_content, rate_moves_with_movement: does_not_fit (the point estimate of "
        rf"platform=a\|b has the opposite sign); entries read: {at['own']}; check: rollback",
        "- S2 (hypothesis, ev1): A release could hold it.",
        "  - fit: release_content, none: cannot_say (a test needs client and server counts; break "
        "location by install day); entries read: none; check: rollback",
    ]


def test_a_hypothesis_outside_the_reasons_has_no_fit_line(case):
    asked = hypothesis(2, IOS, "segment_holds_movement", action="investigate")
    asked = replace(asked, section="recommendations")

    markdown = printed(case, hypothesis(1, IOS, "segment_holds_movement"), asked)

    fits = [line for line in lines_of(markdown) if line.startswith("  - fit:")]
    assert len(fits) == 1 and fits[0] in section(markdown, "Reasons")


def check_of(check, **expect):
    """A `run_check` sentence of iOS whose typed expectation is `expect` (unused values `none`)."""
    return say(
        1,
        "recommendations",
        "Run a check.",
        check=check,
        action="run_check",
        expect=Expect(
            metric=METRIC,
            segment=IOS,
            **{
                "relation": "none",
                "within_days": "none",
                "share_percent": "none",
                "duration_weeks": "none",
                **expect,
            },
        ),
    )


@pytest.mark.parametrize(
    ("check", "expect", "fall", "line"),
    [
        pytest.param(
            "rollback",
            {"relation": "inside_range", "within_days": "14"},
            True,
            "  - support: Daily active players for platform=iOS is back inside its usual range "
            "within 14 days",
            id="a-rollback-is-expected-back-inside-the-range",
        ),
        pytest.param(
            "pause",
            {"relation": "inside_range", "within_days": "7"},
            False,
            "  - support: Daily active players for platform=iOS is back inside its usual range "
            "within 7 days",
            id="a-pause-reads-the-same-for-a-rise",
        ),
        pytest.param(
            "holdout",
            {"relation": "outside_range", "share_percent": "10", "duration_weeks": "2"},
            True,
            "  - support: Daily active players for platform=iOS is higher in the holdout than in "
            "the exposed group after 2 weeks, with 10% of the scope held out",
            id="a-holdout-is-higher-for-a-fall",
        ),
        pytest.param(
            "ramp",
            {"relation": "outside_range", "share_percent": "5", "duration_weeks": "4"},
            False,
            "  - support: Daily active players for platform=iOS is lower in the holdout than in "
            "the exposed group after 4 weeks, with 5% of the scope held out",
            id="a-ramp-is-lower-for-a-rise",
        ),
        pytest.param(
            "experiment",
            {"relation": "outside_range", "share_percent": "20", "duration_weeks": "1"},
            True,
            "  - support: Daily active players for platform=iOS is higher in the holdout than in "
            "the exposed group after 1 weeks, with 20% of the scope held out",
            id="an-experiment-reads-as-a-holdout",
        ),
    ],
)
def test_the_support_line_of_a_run_check_is_written_from_its_check_and_its_expectation(
    check, expect, fall, line
):
    assert support_line(check_of(check, **expect), fall=fall) == line


def test_the_support_line_escapes_the_words_of_a_file():
    sentence = replace(
        check_of("rollback", relation="inside_range", within_days="7"),
        expect=Expect(
            metric="Players *new*",
            segment="platform=a|b",
            relation="inside_range",
            within_days="7",
            share_percent="none",
            duration_weeks="none",
        ),
    )

    assert support_line(sentence, fall=True) == (
        r"  - support: Players \*new\* for platform=a\|b is back inside its usual range "
        "within 7 days"
    )


# ----------------------------------------------------------------------------- not supported


def dropped_pair():
    """Two sentences that failed their checks: the first with a rule that failed twice."""
    first = Dropped(
        sentence=say(3, "where", "UNIQUE-TEXT of S3.", segment=IOS),
        problems=(
            Problem(code="D5", where="S3", message="UNIQUE-MESSAGE one"),
            Problem(code="D2", where="S3 text", message="UNIQUE-MESSAGE two"),
            Problem(code="D5", where="S3 cites", message="UNIQUE-MESSAGE three"),
        ),
    )
    second = Dropped(
        sentence=say(4, "reasons", "UNIQUE-TEXT of S4."),
        problems=(Problem(code="D15", where="S4", message="UNIQUE-MESSAGE four"),),
    )
    return first, second


def test_the_sentences_that_were_dropped_are_named_by_rule_and_place_and_never_by_text(case):
    markdown = render_markdown(replace(case, dropped=dropped_pair()))

    assert section(markdown, "Not supported") == [
        "- S3 (where): rules D5, D2",
        "  - [D5] S3",
        "  - [D2] S3 text",
        "  - [D5] S3 cites",
        "- S4 (reasons): rules D15",
        "  - [D15] S4",
    ]
    assert headings(markdown)[-3:] == ["## Not shown", "## Not supported", "## Provenance"]
    assert "- status: trimmed (2 sentence(s) not supported)" in markdown
    assert "UNIQUE" not in markdown


# ----------------------------------------------------------------------------- the JSON


def test_the_json_holds_the_kept_sentences_as_written_and_the_dropped_by_rule_and_place(case, at):
    asked = say(
        1,
        "recommendations",
        "Check iOS.",
        at["own"],
        kind="acts",
        metric=METRIC,
        windows="W1",
        segment=IOS,
        action="run_check",
        expect=Expect(
            metric=METRIC,
            segment=IOS,
            relation="outside_range",
            within_days="14",
            share_percent="none",
            duration_weeks="none",
        ),
    )
    twice = say(2, "where", "iOS fell.", at["own"], at["own"], segment=IOS)

    kept = DraftReport(sentences=(asked, twice))

    raw = render_json(replace(case, kept=kept, dropped=dropped_pair()))
    data = json.loads(raw)

    assert list(data["sentences"][0]) == [
        *("id", "section", "text", "cites", "kind", "metric", "windows", "segment", "event"),
        *("age", "cause_kind", "predicts", "check", "expect", "action"),
    ]
    assert data["sentences"][0] == {
        "id": "S1",
        "section": "recommendations",
        "text": "Check iOS.",
        "cites": [at["own"]],
        "kind": "acts",
        "metric": METRIC,
        "windows": "W1",
        "segment": IOS,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": {
            "metric": METRIC,
            "segment": IOS,
            "relation": "outside_range",
            "within_days": "14",
            "share_percent": "none",
            "duration_weeks": "none",
        },
        "action": "run_check",
    }
    assert data["sentences"][1]["cites"] == [at["own"], at["own"]]  # as the model wrote them
    assert data["sentences"][1]["expect"] is None
    assert data["dropped"] == [
        {
            "id": "S3",
            "section": "where",
            "problems": [
                {"code": "D5", "where": "S3"},
                {"code": "D2", "where": "S3 text"},
                {"code": "D5", "where": "S3 cites"},
            ],
        },
        {"id": "S4", "section": "reasons", "problems": [{"code": "D15", "where": "S4"}]},
    ]
    assert "UNIQUE" not in raw
    assert data["verification"] == {
        "rules": [f"D{n}" for n in range(1, 20)],
        "problems_left": [],
        "blockers_missing": [],
    }
    closed = data["mapping"]["closed_sets"]
    assert list(closed) == [
        *("sections", "metrics", "segments", "events", "offered_events", "ages"),
        *("dimensions", "read_sources", "audit_sources", "actions"),
    ]
    assert (closed["metrics"], closed["events"], closed["actions"]) == (
        [METRIC, "D1 retention of installs"],
        ["ev1", "ev2", "ev3", "ev4", "ev5", "ev6"],
        ["provide_data", "investigate", "run_check", "product_action"],
    )


# ----------------------------------------------------------------------------- the Mapping block

FULL = ClosedSets(
    sections=("premise", "what_moved", "range", "where", "coincides", "reasons"),
    metrics=(METRIC,),
    segments=("all", IOS),
    events=("ev1", "ev2"),
    offered_events=("ev2",),
    ages=(1, 7),
    dimensions=("platform", "country"),
    read_sources=("release_notes", "incident_log"),
    audit_sources=("server_logs",),
    actions=("provide_data", "investigate"),
)
EMPTY = replace(
    FULL,
    sections=(),
    segments=("a|b",),
    events=(),
    offered_events=(),
    ages=(),
    dimensions=(),
    audit_sources=(),
    actions=(),
)
EXPECT = (
    "  - expect: relation inside_range, outside_range; within_days 7, 14, 28; "
    "share_percent 5, 10, 20; duration_weeks 1, 2, 4"
)


@pytest.mark.parametrize(
    ("closed", "lines"),
    [
        pytest.param(
            FULL,
            [
                "- closed sets",
                "  - sections: premise, what_moved, range, where, coincides, reasons",
                f"  - metrics: {METRIC}",
                f"  - segments: all, {IOS}",
                "  - events: ev1, ev2 (offered)",
                "  - ages: 1, 7",
                "  - split_by: platform, country",
                "  - read_source: release_notes, incident_log",
                "  - instrumentation_audit: server_logs",
                "  - actions: provide_data, investigate",
                EXPECT,
            ],
            id="every-set-and-the-events-that-are-offered",
        ),
        pytest.param(
            EMPTY,
            [
                "- closed sets",
                "  - sections: none",
                f"  - metrics: {METRIC}",
                r"  - segments: a\|b",
                "  - events: none",
                "  - ages: none",
                "  - split_by: none",
                "  - read_source: release_notes, incident_log",
                "  - instrumentation_audit: none",
                "  - actions: none",
                EXPECT,
            ],
            id="a-set-with-no-value-and-a-word-of-a-file",
        ),
    ],
)
def test_the_mapping_block_ends_with_the_closed_sets_of_the_run(case, closed, lines):
    without = mapping_block(case.header, None, header_source="header.md")

    block = mapping_block(case.header, closed, header_source="header.md")

    assert block[: len(without)] == without
    assert block[len(without) :] == lines


def test_the_mapping_of_the_report_puts_the_closed_sets_before_what_the_run_did_not_use(case):
    mapping = section(render_markdown(case), "Mapping")

    start = mapping.index("- closed sets")
    assert mapping.index("- basis: week_over_week") < start
    assert all(line.startswith("  - ") for line in mapping[start + 1 : -1])
    assert mapping[-1] == "- premise: read"


# ----------------------------------------------------------------------------- hostile text


def planted(case, text):
    """The string in each place where a model or a file writes into the lines of a sentence: the
    sentence, its segment, its check, a cited entry and the place of a problem."""
    fact = Fact(label=text, text=text, file="brief.md", location="paragraph 9", trust="parsed")
    ledger = case.ledger.extended([fact])
    cited = id_of(ledger, "paragraph 9")
    segment = f"platform={text}"
    kept = (
        say(1, "conclusions", text, cited, segment=segment),
        hypothesis(2, segment, "segment_holds_movement", cited, check=f"split_by {text}"),
    )
    problem = Problem(code="D5", where=text, message=text)
    dropped = (Dropped(sentence=say(3, "where", text), problems=(problem,)),)
    return replace(case, ledger=ledger, kept=DraftReport(sentences=kept), dropped=dropped)


@pytest.mark.parametrize("name", HOSTILE)
def test_text_of_a_model_or_a_file_cannot_make_structure_in_the_lines_of_a_sentence(case, name):
    text = HOSTILE[name]

    plain = render_markdown(planted(case, "plain text"))
    hostile = render_markdown(planted(case, text))

    assert shape(hostile) == shape(plain)  # the same lines, marks and links
    assert not any(unicodedata.category(c) in INVISIBLE for c in hostile if c != "\n")
    assert not any(c in BLANK_LOOKING for c in hostile)
    raw = render_json(planted(case, text))
    raw.encode("utf-8")  # a lone surrogate must not make the file unwritable
    data = json.loads(raw)
    assert data["sentences"][0]["text"] == text  # the JSON holds it as it is
    assert data["dropped"][0]["problems"][0]["where"] == text


# ----------------------------------------------------------------------------- the final text


def test_text_of_a_model_cannot_stand_for_a_blocker_line_that_is_not_printed(case, at):
    must_hold = tuple(blocker_line(blocker) for blocker in blockers_printed(case.gates))
    kept = (
        say(1, "conclusions", "One week is read against one week.", at["basis"]),
        say(2, "recommendations", "Give the change log.", at["unchecked"], action="provide_data"),
    )
    assert missing_blockers(printed(case, *kept), must_hold) == ()  # the sections hide none
    forged = (say(3, "conclusions", f"Fine.\n{must_hold[0]}"),)
    unprinted = replace(case, gates=replace(case.gates, blockers=()))

    markdown = printed(unprinted, *forged)

    assert missing_blockers(markdown, must_hold) == must_hold
