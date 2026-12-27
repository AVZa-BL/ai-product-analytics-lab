"""The table of sections, cell by cell: the kinds and the families of entries each section takes.

The table is typed here as the contract prints it. A sentence of a kind or a family inside its
cell is accepted, and one outside is refused, in every section. A `parsed` entry is the cell of
check 2 and is not tried here. The caps are the last column.
"""

from __future__ import annotations

import pytest

from analyst_iv_diagnose.draft import KINDS, SECTIONS, ClosedSets, DraftReport, Sentence
from analyst_iv_diagnose.gates import ACTIONS
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import FAMILY_ORDER, make, parse
from analyst_iv_diagnose.parameters import MAX_SENTENCES
from analyst_iv_diagnose.verify_binding import check_binding

METRIC = "Daily active players"
ALL = frozenset(FAMILY_ORDER)
# section: (kinds, what it may cite, cap). `retention:definition` is the one statistic of the family
# the section may cite, `parameters:L` the one parameter.
TABLE = {
    "premise": (
        ("describes",),
        {"premise", "movement", "split", "event", "retention:definition"},
        5,
    ),
    "what_moved": (
        ("describes",),
        {"movement", "window", "check", "retention:definition"},
        4,
    ),
    "range": (
        ("describes",),
        {"range", "looks", "check", "movement", "window", "parameters", "retention:definition"},
        4,
    ),
    "where": (
        ("describes", "accounts"),
        {
            "split",
            "funnel",
            "retention",
            "installs",
            "lifecycle",
            "movement",
            "window",
            "looks",
            "check",
        },
        16,
    ),
    "coincides": (
        ("coincides", "describes"),
        {
            "event",
            "relation",
            "candidates",
            "coverage",
            "range",
            "movement",
            "window",
            "contrast",
            "retention:definition",
            "installs",
            "parameters:L",
        },
        6,
    ),
    "reasons": (("hypothesis",), ALL, 6),
    "conclusions": (("describes", "accounts", "coincides"), ALL, 4),
    "recommendations": (("describes", "hypothesis", "acts"), ALL, 6),
}
# One location of each family, and a second of `retention` and of `parameters` for the cells that
# take only one statistic of them: the case is `family` or `family:statistic`.
LOCATIONS = {
    "parameters:L": make("parameters", name="L", stat="value"),
    "parameters:top_segments": make("parameters", name="top_segments", stat="value"),
    "window": make("window", win="W1", stat="dates"),
    "check": make("check", name="rows_complete", stat="state"),
    "movement": make("movement", metric=METRIC, win="W1", seg="all", stat="change"),
    "split": make(
        "split", metric=METRIC, win="W1", dim="platform", seg="platform=iOS", stat="base"
    ),
    "funnel": make("funnel", metric=METRIC, win="W1", step="install", stat="rate_base"),
    "range": make("range", metric=METRIC, win="W1", seg="all", stat="n"),
    "looks": make("looks", stat="m"),
    "premise": make("premise", stat="size_brief"),
    "event": make("event", ev="ev5", stat="description"),
    "relation": make(
        "relation", metric=METRIC, win="W1", seg="platform=iOS", ev="ev5", stat="lag_start"
    ),
    "candidates": make("candidates", win="W1", seg="platform=iOS", stat="n_in_L"),
    "coverage": make("coverage", stat="events_listed"),
    "lifecycle": make("lifecycle", metric=METRIC, win="W1", seg="all", stat="new"),
    "retention:definition": make(
        "retention", metric=METRIC, win="W1", age="1", seg="all", stat="definition"
    ),
    "retention:cell_state": make(
        "retention", metric=METRIC, win="W1", age="1", seg="all", stat="cell_state"
    ),
    "installs": make("installs", win="W1", seg="all", stat="change_pct"),
    "contrast": make("contrast", ev="ev5", age="1", seg="all", stat="rate_before"),
    "gate": make("gate", ev="ev5", stat="state"),
}
CLOSED = ClosedSets(
    sections=SECTIONS,
    metrics=(METRIC,),
    segments=("all", "platform=iOS"),
    events=("ev5",),
    offered_events=(),
    ages=(1,),
    dimensions=("platform",),
    read_sources=(),
    audit_sources=(),
    actions=ACTIONS,
)


def refusals(section: str, kind: str, location: str) -> list[str]:
    """The problems of one sentence of this section and kind that cites one entry, whose typed
    fields are the entry's own, so that no field disagrees."""
    keys = parse(location).keys
    ledger = Ledger(
        [
            Entry(
                id="E1",
                label="entry",
                text="1",
                value=1.0,
                unit=None,
                file="analyst-iv-diagnose",
                location=location,
                trust="computed",
            )
        ]
    )
    sentence = Sentence(
        id="S1",
        section=section,  # type: ignore[arg-type]
        text="x",
        cites=("E1",),
        kind=kind,  # type: ignore[arg-type]
        metric=keys.get("metric"),
        windows=keys.get("win"),  # type: ignore[arg-type]
        segment=keys.get("seg"),
        event=keys.get("ev"),
        age=int(keys["age"]) if "age" in keys else None,
        cause_kind=None,
        predicts=None,
        check=None,
        expect=None,
        action=None,
    )
    found = check_binding(DraftReport(sentences=(sentence,)), ledger, CLOSED)
    return [f"{problem.code} {problem.message}" for problem in found]


@pytest.mark.parametrize("section", TABLE)
@pytest.mark.parametrize("case", LOCATIONS)
def test_a_section_takes_the_entries_of_its_cell_and_refuses_the_others(
    section: str, case: str
) -> None:
    kinds, cites, _ = TABLE[section]
    inside = case in cites or case.partition(":")[0] in cites

    found = refusals(section, kinds[0], LOCATIONS[case])

    if inside:
        assert found == []
    else:
        assert len(found) == 1
        assert found[0].startswith("D5 family not allowed")


@pytest.mark.parametrize("section", TABLE)
@pytest.mark.parametrize("kind", KINDS)
def test_a_section_takes_the_kinds_of_its_cell_and_refuses_the_others(
    section: str, kind: str
) -> None:
    found = refusals(section, kind, LOCATIONS["movement"])

    refused = any(m.startswith("D5 kind not allowed") for m in found)
    assert refused == (kind not in TABLE[section][0])


def test_the_caps_are_those_of_the_table() -> None:
    caps = {section: cap for section, (_, _, cap) in TABLE.items()}

    assert caps == MAX_SENTENCES
    assert sum(caps.values()) == 51
