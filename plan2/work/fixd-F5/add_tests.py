"""Add the F5 tests to tests/test_verify_figures.py and tests/test_figures.py (python3 -I, once)."""
import sys

root = sys.argv[1]

# ---- test_verify_figures.py: rows at the end of DIRECTION
path = f"{root}/tests/test_verify_figures.py"
text = open(path).read()
anchor = '''        id="an-unsigned-figure-with-no-direction-word-is-compared-as-written",
    ),
]
'''
assert text.count(anchor) == 1
rows = '''        id="an-unsigned-figure-with-no-direction-word-is-compared-as-written",
    ),
    pytest.param(
        "Daily active players are 7.99% down on the week.",
        ("E1",),
        [],
        id="down-after-the-figure-reads-it-as-a-fall",
    ),
    pytest.param(
        "Android is 2.08% up on the week.",
        ("E5",),
        [],
        id="up-after-the-figure-reads-it-as-a-rise",
    ),
    pytest.param(
        "Android is 2.08% down on the week.",
        ("E5",),
        ["[D2] S1: direction: 'down' reads 2.08% as a fall, but E5 holds 2.08, which is a rise"],
        id="down-after-the-figure-over-a-rise-is-refused",
    ),
    pytest.param(
        "Daily active players are 7.99% up on the week.",
        ("E1",),
        ["[D2] S1: direction: 'up' reads 7.99% as a rise, but E1 holds -7.99, which is a fall"],
        id="up-after-the-figure-over-a-fall-is-refused",
    ),
    pytest.param(
        "Daily active players fell from 5,688.7 down to 5,234.4.",
        ("E1", "E2", "E3"),
        [],
        id="down-to-after-a-figure-is-no-direction-of-that-figure",
    ),
    pytest.param(
        "Daily active players are at 5,234.4 down by 7.99%.",
        ("E1", "E3"),
        [],
        id="down-by-after-a-figure-is-the-direction-of-the-next-figure",
    ),
    pytest.param(
        "Daily active players declined 7.99%.",
        ("E1",),
        [
            "[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding; E1 is negative: quote "
            "it with its minus sign, or next to one of the words that say a fall (fell, dropped, "
            "lost, down, below; no other word is read)"
        ],
        id="a-word-that-is-not-read-is-told-with-the-words-that-are",
    ),
    *[
        pytest.param(
            f"Daily active players fell {written}.",
            ("E1",),
            [
                "[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding; E1 is negative, "
                f"and the figure stands in {markup}, which comes between it and the word that says"
            ],
            id=f"a-figure-in-{name}-is-told-to-be-plain-text",
        )
        for written, markup, name in (
            ("**7.99%**", "Markdown emphasis", "emphasis"),
            ("`7.99%`", "a code span", "a-code-span"),
        )
    ],
    pytest.param(
        "Daily active players fell 7.99%[1].",
        ("E1",),
        ["[D2] S1: figure: 1 is not -7.99 (E1) at the stated rounding; it is a footnote marker"],
        id="a-footnote-marker-is-named",
    ),
]
'''
open(path, "w").write(text.replace(anchor, rows))

# ---- test_figures.py: one test after the test of held dates
path = f"{root}/tests/test_figures.py"
text = open(path).read()
anchor = '''def test_a_date_is_held_by_its_day_and_an_instant_by_its_moment(stated, written, expected) -> None:
    (said,) = scan_dates(stated)
    assert any(held.holds(said) for held in scan_dates(written)) is expected
'''
assert text.count(anchor) == 1
new = anchor + '''

@pytest.mark.parametrize(
    ("text", "days"),
    [
        # a day and a month that exist and four digits of year are a date, in the order of the text
        ("the week that began on 23.11.2026.", ["2026-11-23"]),
        ("between 1.1.2025 and 07.01.2025", ["2025-01-01", "2025-01-07"]),
        ("from 31.12.2026 to 2026-12-30", ["2026-12-31", "2026-12-30"]),
        # a day that is none is only the text it is written as
        ("on 31.02.2026", ["31.02.2026"]),
        # the bounds of a day and of a month
        ("on 32.12.2026, 31.13.2026, 0.12.2026 and 12.0.2026", []),
        # every other dotted chain is a version number
        ("in iOS 3.4.1, 0.1.0 and v1.12.2026, as in 01.01.25 and 10.0.12.2026", []),
    ],
)
def test_a_date_written_with_dots_is_a_date_and_any_other_dotted_chain_is_a_version(
    text, days
) -> None:
    assert [stamp.day for stamp in scan_dates(text)] == days
    assert scan(text) == ()
'''
open(path, "w").write(text.replace(anchor, new))
print("ok")
