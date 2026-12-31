"""What the report prints and writes that no other test pins: the lines that follow a recommendation
of an event, the direction that its support line reads from the headline, the keys of the mapping of
a run that stopped before its header, and the mode of the files.

The case is the fixture of the rules with no retention table (ev5 is open); a Diagnosis is built by
hand around it and the sentences are typed here. Nothing here needs a network, a key or a model.
"""

import json
import os
import stat
from dataclasses import replace

import pytest

from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.report import (
    OUTPUT_NAMES,
    Diagnosis,
    render_json,
    render_markdown,
    write_outputs,
)
from analyst_iv_diagnose.tables import data_needs_line, support_line
from tests.rules_harness import fixture, id_of
from tests.test_report import KEYS, QUESTION, section
from tests.test_report_sections import IOS, METRIC, check_of, say

HOLDOUT = {"relation": "outside_range", "share_percent": "10", "duration_weeks": "2"}
ROLLBACK = {"relation": "inside_range", "within_days": "14"}
# A run that stopped before its header was usable: no header, nothing computed, no gates.
NO_HEADER = Diagnosis(
    header=None,
    records=(),
    ledger=Ledger(),
    computed=None,
    gates=None,
    closed=None,
    kept=None,
    dropped=(),
    questions=(QUESTION,),
    logs=(),
    parameters=PARAMETERS,
    no_model=True,
)


def kept_by(made, *sentences, change=None):
    """The report of the case with these sentences as the kept draft; `change`, when given, is the
    value of the headline's change over the whole."""
    ledger = made.ledger
    if change is not None:
        at = id_of(ledger, make("movement", metric=METRIC, win="W1", seg="all", stat="change_pct"))
        ledger = Ledger(replace(e, value=change) if e.id == at else e for e in ledger)
    return Diagnosis(
        header=made.header,
        records=(),
        ledger=ledger,
        computed=None,
        gates=made.gates,
        closed=made.closed,
        kept=DraftReport(sentences=sentences),
        dropped=(),
        questions=(),
        logs=(),
        parameters=PARAMETERS,
        no_model=False,
        replay_origin="hand-written",
    )


@pytest.mark.parametrize(
    ("change", "check", "expect", "fall"),
    [
        pytest.param(-0.5, "holdout", HOLDOUT, True, id="a-fall-is-expected-higher-in-the-holdout"),
        pytest.param(0.0, "holdout", HOLDOUT, False, id="no-change-is-not-a-fall"),
        pytest.param(
            -0.5, "rollback", ROLLBACK, True, id="a-rollback-needs-the-series-of-the-scope"
        ),
    ],
)
def test_a_run_check_of_an_open_event_reads_the_sign_of_the_headline_and_its_own_check(
    change, check, expect, fall
):
    sentence = replace(check_of(check, **expect), segment=IOS, event="ev5")

    lines = render_markdown(kept_by(fixture("noretention"), sentence, change=change)).split("\n")

    at = lines.index("- S1 (acts, platform=iOS, ev5): Run a check.")
    assert lines[at + 1 : at + 3] == [support_line(sentence, fall=fall), data_needs_line(check)]


def test_an_investigation_that_names_an_event_is_not_followed_by_the_gate_of_that_event():
    investigate = say(
        1,
        "recommendations",
        "Read the release notes for iOS: x.",
        kind="hypothesis",
        segment=IOS,
        event="ev5",
        action="investigate",
    )

    markdown = render_markdown(kept_by(fixture("noretention"), investigate))

    assert section(markdown, "Recommendations") == [
        "- S1 (hypothesis, platform=iOS, ev5): Read the release notes for iOS: x."
    ]


def test_the_mapping_of_the_json_of_a_run_that_stopped_before_its_header_has_every_key_empty():
    mapping = json.loads(render_json(NO_HEADER))["mapping"]

    assert list(mapping.items()) == [(key, None) for key in KEYS["mapping"].split()]


def test_the_files_are_written_as_plain_files_under_the_umask(tmp_path):
    before = os.umask(0o022)
    try:
        write_outputs(NO_HEADER, tmp_path)
    finally:
        os.umask(before)

    assert [stat.S_IMODE((tmp_path / name).stat().st_mode) for name in OUTPUT_NAMES] == [0o644] * 2
