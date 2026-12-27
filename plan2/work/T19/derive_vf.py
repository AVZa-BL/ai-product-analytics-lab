import re
from pathlib import Path

path = Path("sandbox2/analyst-iv-diagnose/tests/test_verify_figures.py")
s = Path("base/analyst-iv/tests/test_verify_figures.py").read_text()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:70], s.count(old))
    s = s.replace(old, new)


def cut(start, end, new=""):
    """Replace s[start:end) where start/end are unique markers (end marker kept)."""
    global s
    assert s.count(start) == 1, (start[:70], s.count(start))
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + s[j:]


# --- docstring and imports
cut('"""V2 and V6:', "from __future__ import annotations", '''"""D2, D3 and D4: does every figure, date and period token of a sentence equal a cited entry's at
the rounding the sentence states, does a figure carry the hedge of the figure it quotes, no more
and no less, and do parsed entries stand only in the premise?

The sentences are built by hand and checked against small ledgers written the way the readers and
the computed families write their entries (digits as the families print them, units as
`vocab.UNITS` gives them); the last test reads the ledger of the case. In the tables each row is a
faithful sentence and the one edit that makes it wrong. The faithful sentence must pass, so a row
cannot fail for any other reason. How a figure is read (signs, units, rounding, the hedge words)
has its own tests; a row here shows that the verifier applies them, and what it says when they
refuse. A message starts with the phrase that names its fault, which the rows of the rules assert.
"""

''')
cut("import re\n", "def computed(", '''import re
from collections import Counter
from decimal import Decimal
from typing import Any

import pytest

from analyst_iv_diagnose import figures, verify_figures
from analyst_iv_diagnose.draft import SECTIONS, ClosedSets, DraftReport, Sentence
from analyst_iv_diagnose.figures import agrees as agrees_in_the_verifier
from analyst_iv_diagnose.figures import read_figure
from analyst_iv_diagnose.ledger import Fact, Ledger, build_ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_figures import check_figures
from analyst_iv_diagnose.vocab import Unit
from tests.blanks import BLANK_CHARACTERS
from tests.rules_harness import fixture


''')

# --- helpers
rep('''    """An entry the way computed.py writes one: Referee's digits and the value they write."""''',
    '''    """An entry the way a computed family writes one: its digits and the value they write."""''')
rep('''    """An entry the way a reader writes one: a cell has a label and is typed by read_figure; a
    paragraph has none and no value."""
    value, unit = read_figure(text)''',
    '''    """An entry the way a reader writes one: a cell has a label and is typed by read_figure; a
    paragraph has none and no value (the reader types no paragraph, a lone `1,5` included)."""
    value, unit = read_figure(text) if label else (None, None)''')
cut(
    "        # E26 to E30: the arms of the test",
    "\n    ]\n)\n\n\ndef sentence(",
    '        parsed("", "1,5", "paragraph 17"),  # E26, a number in a format that is not read',
)

# --- sentence(), lines(), assert_lines()
cut(
    "def sentence(**fields: Any) -> Sentence:",
    "def assert_lines(",
    '''def sentence(**fields: Any) -> Sentence:
    """An honest sentence about the treatment's rate, with the fields given changed. It stands in
    the premise: the entries of this ledger are parsed, and only a premise sentence may cite one."""
    base: dict[str, Any] = {
        "id": "S1",
        "section": "premise",
        "text": "Treatment converted at 4.60%.",
        "cites": ("E2",),
        "kind": "describes",
        "metric": None,
        "windows": None,
        "segment": None,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    }
    return Sentence(**{**base, **fields})


# The closed sets are part of the signature of a check; this one reads the names from the entries.
CLOSED = ClosedSets(
    sections=SECTIONS,
    metrics=(),
    segments=("all",),
    events=(),
    offered_events=(),
    ages=(),
    dimensions=(),
    read_sources=(),
    audit_sources=(),
    actions=(),
)


def lines(*sentences: Sentence, ledger: Ledger = LEDGER) -> list[str]:
    """The problem lines (what the repair loop sends back to the model) for these sentences."""
    return [p.line() for p in check_figures(DraftReport(sentences=sentences), ledger, CLOSED)]


''')

# --- the hypothesis helper and the first rows
cut('HYPOTHESIS = {', "V2 = [", "")
cut('''    pytest.param(
        HYPOTHESIS,
        {"test": "Rerun for 14 days and compare the weeks."},''', '''    pytest.param(
        {"text": "Control had 202,433 players and variant_b 202,519.", "cites": ("E4", "E5")},
        {"text": "Control had 202,430 players and variant_b 202,510."},''', "")
rep('''        ["E10 is negative''' if False else '''            "2.00 pp is not -0.020000 (E10) at the stated rounding; E10 is negative: quote it "
            "with its minus sign, which a loss or a fall in words does not carry"''',
    '''            "2.00 pp is not -0.020000 (E10) at the stated rounding; E10 is negative: quote it "
            "with its minus sign, or right after a word that says the fall"''')

# --- the arms and the counts of the parts of a test
cut(
    "    # An arm may be named with a number: the digits of a name",
    "    # The registered alpha and the confidence level are claims of their own",
    '''    # A count of the parts of a test is a figure like any other: the entry must hold it.
    pytest.param(
        {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
        {"text": "In a 3-arm test of 5 checks, treatment converted at 4.60% in 2 groups."},
        [
            "3 is not 4.60% (E2) at the stated rounding",
            "5 is not 4.60% (E2) at the stated rounding",
            "2 is not 4.60% (E2) at the stated rounding",
        ],
        id="a-count-of-the-parts-of-a-test-is-a-figure",
    ),
    # a brief that holds `1,5` alone is no number: its digits are two figures, and 1.5 is neither
    pytest.param(
        {"text": "The brief gives 1 and 5.", "cites": ("E26",)},
        {"text": "The brief gives 1.5."},
        ["1.5 is not 1 (E26), 5 (E26) at the stated rounding"],
        id="a-lone-number-in-a-format-that-is-not-read-has-no-decimal-comma",
    ),
''')

# --- the tables' tests
rep('''def test_V2_a_number_must_equal_a_cited_entry_at_the_stated_rounding(''',
    '''def test_D2_a_number_must_equal_a_cited_entry_at_the_stated_rounding(''')
rep('''assert_lines(lines(sentence(**{**faithful, **edit})), "V2", "S1", fragments)''',
    '''assert_lines(lines(sentence(**{**faithful, **edit})), "D2", "S1", fragments)''')
rep("V6 = [", "D4 = [")
rep('''@pytest.mark.parametrize(("faithful", "edit", "fragments"), V6)
def test_V6_a_figure_carries_the_hedge_of_the_entry_it_quotes(''',
    '''@pytest.mark.parametrize(("faithful", "edit", "fragments"), D4)
def test_D4_a_figure_carries_the_hedge_of_the_entry_it_quotes(''')
rep('''assert_lines(lines(sentence(**{**faithful, **edit})), "V6", "S1", fragments)''',
    '''assert_lines(lines(sentence(**{**faithful, **edit})), "D4", "S1", fragments)''')
rep('''pytest.param(
            "Control had 202,433 players.", ("E4", "E99"), id="a-cite-the-ledger-lacks-is-for-V1"
        ),''', '''pytest.param(
            "Control had 202,433 players.", ("E4", "E99"), id="a-cite-the-ledger-lacks-is-for-D1"
        ),''')
rep('''def test_V2_a_character_that_draws_as_nothing_is_read_as_nothing_and_as_a_space(''',
    '''def test_D2_a_character_that_draws_as_nothing_is_read_as_nothing_and_as_a_space(''')
rep('''all(line.startswith("[V2] S1: ") for line in refused)''',
    '''all(line.startswith("[D2] S1: ") for line in refused)''')

# --- order, codes and places
cut(
    "def test_every_problem_names_its_sentence_in_order_and_can_be_repaired() -> None:",
    "TOO_MANY = ",
    '''def test_every_problem_names_its_sentence_in_order_and_can_be_repaired() -> None:
    wrong = sentence(id="S1", text="Treatment converted at 4.7%.")
    honest = sentence(id="S2")
    hedged = sentence(id="S3", text="Treatment converted at over 5%.")

    found = check_figures(DraftReport(sentences=(wrong, honest, hedged)), LEDGER, CLOSED)

    assert [(p.code, p.where) for p in found] == [("D2", "S1"), ("D4", "S3")]
    assert all(p.repairable for p in found)  # the model can fix each, so each goes back to it


def quoted_forms(entry: Any) -> list[str]:
    """How a sentence may quote a numeric entry: as the family prints it, or as a percent or in
    points (a fraction as the computed difference of two proportions is, two places moved)."""
    if entry.unit == "percent":
        return [f"{entry.text}%"]
    if entry.unit == "pp":
        return [f"{Decimal(entry.text).scaleb(2):f} pp"]
    return [entry.text]


def test_every_number_of_the_case_can_be_quoted_and_a_changed_one_cannot() -> None:
    ledger = fixture("case").ledger
    quotable = [entry for entry in ledger if entry.value is not None]
    assert {entry.unit for entry in quotable} >= {None, "percent", "pp"}
    for entry in quotable:
        for form in quoted_forms(entry):
            made = sentence(text=f"The ledger holds {form}.", cites=(entry.id,))
            assert lines(made, ledger=ledger) == [], (entry.id, form)
        changed = re.sub(r"\\d", lambda m: str((int(m[0]) + 1) % 10), entry.text, count=1)
        wrong = sentence(text=f"The ledger holds {changed}.", cites=(entry.id,))
        found = lines(wrong, ledger=ledger)
        assert len(found) == 1 and found[0].startswith("[D2] S1: figure: "), (entry.id, found)


''')
cut(
    'TOO_MANY = "[V2] S1: a sentence states at most 50 figures; split it"',
    "@pytest.fixture\ndef calls(",
    'TOO_MANY = "[D2] S1: figure: a sentence states at most 50 figures; split it"\n\n\n',
)
rep('monkeypatch.setattr("analyst_iv.verify_figures.agrees", counted)',
    'monkeypatch.setattr("analyst_iv_diagnose.verify_figures.agrees", counted)')
rep('"""The figures that V2 sets against a cited figure, one for each call of `agrees`."""',
    '"""The figures that D2 sets against a cited figure, one for each call of `agrees`."""')
rep("def test_V2_reads_the_first_fifty_figures_of_a_sentence_and_says_once_that_there_are_more(",
    "def test_D2_reads_the_first_fifty_figures_of_a_sentence_and_says_once_that_there_are_more(")
rep('    assert wrong[0] == TOO_MANY and len(wrong) == 21 and wrong[1].startswith("[V2] S1: 1 is not")',
    '    assert wrong[0] == TOO_MANY and len(wrong) == 21\n'
    '    assert wrong[1].startswith("[D2] S1: figure: 1 is not")')
cut(
    "def test_V2_reads_the_text_and_the_test_of_a_hypothesis_as_one_sentence_of_fifty_figures(",
    "def test_the_figures_and_dates_of_an_entry_are_read_once",
    "",
)
rep('''    quote = "[V2] S1: {} is not 400 (E1) at the stated rounding; "''',
    '''    quote = "[D2] S1: figure: {} is not 400 (E1) at the stated rounding; "''')
rep('''        "[V2] S1: 2026-01-01 is not a date or time of any cited entry; "
        "quote it as the evidence writes it",
        "[V2] S1: 2026-01-02 is not a date or time of any cited entry; it is a figure of E301, "''',
    '''        "[D2] S1: period token: 2026-01-01 is not a date or time of any cited entry; "
        "quote it as the evidence writes it",
        "[D2] S1: period token: 2026-01-02 is not a date or time of any cited entry; it is a "
        "figure of E301, "''')
rep('''        "which the sentence does not cite; cite that entry, or change the date",
    ]
    read:''', '''        "which the sentence does not cite; cite that entry, or change the date",
    ]
    read:''')
rep("def test_V2_says_how_many_it_left_out_only_when_it_did_leave_some_out(",
    "def test_D2_says_how_many_it_left_out_only_when_it_did_leave_some_out(")
rep('    assert found[-1].endswith("more (not listed; mend the ones above first)") is (wrong > 20)',
    '    rest = f"and {wrong - 20} more (not listed; mend the ones above first)"\n'
    '    assert found[-1].endswith(rest) is (wrong > 20)')
s += Path("work/T19/new_vf_tests.py").read_text()
path.write_text(s)
