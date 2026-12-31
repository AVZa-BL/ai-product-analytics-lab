"""D13: five readings of the frames that no other test pins: the date of F6, a withheld first day
of an installs statement, the window of a sentence that declares none, the segment of the contrast
that F5 reads, and the shapes that the model is offered for an installs clause it did not write
correctly. Each case asserts the phrase that starts its problem line, the shapes that the line
offers, or that no D13 line is written.
"""

from __future__ import annotations

from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.verify_binding import check_binding
from tests.rules_harness import fixture, typed
from tests.test_event_frames import FILTER, IOS, binding, filter_frame, ledger, refused, sentence
from tests.test_retention_words import CONTRAST


def test_the_date_of_an_f6_frame_is_the_date_of_the_event() -> None:
    found = binding("iOS 3.4 is dated 2026-11-20, 2 days after the onset of iOS.", lag=-2)

    assert refused(found, "D13 frame slot: the date is 2026-11-20")


def test_an_installs_statement_whose_first_day_the_ledger_withholds_is_refused() -> None:
    held = ledger()
    first_day = f'seg="{IOS}"|stat="first_day_below_base"'
    held = held.withhold(e.id for e in held if e.location.endswith(first_day))
    report = DraftReport(sentences=(sentence(f"iOS 3.4 {filter_frame()}.", FILTER, held),))

    found = check_binding(report, held, fixture("case").closed)

    assert [p.message for p in found if p.code == "D13"] == [
        "frame slot: the first day has no entry in the ledger to be read against"
    ]


def test_the_filter_of_a_sentence_that_declares_no_window_reads_the_installs_of_w1() -> None:
    assert binding(f"iOS 3.4 {filter_frame()}.", cites=FILTER, windows=None) == []


def test_an_unrecognised_installs_clause_is_refused_with_the_three_shapes_that_can_be_written() -> None:
    found = binding(f"iOS 3.4 {filter_frame(installs='the installs were fine')}.", cites=FILTER)

    (line,) = [line for line in found if line.startswith("D13 installs clause")]
    for shape in (
        "installs fell <x>%",
        "`the daily installs of the scope were not read`",
        "`the installs of the scope were not read`",
    ):
        assert shape in line


def test_the_contrast_frame_reads_the_contrast_of_the_event_when_the_sentence_declares_no_segment() -> None:
    row = {**CONTRAST, "segment": "none"}
    held = fixture(row["fixture"])

    found = check_binding(typed(row), held.ledger, held.closed)

    assert [p for p in found if p.code == "D13"] == []
