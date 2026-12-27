

# The entries of the computed families and of the sender's files, as the case writes them (the
# location is the carrier of the metric, the segment and the event).
def family(kind: str, text: str, value: float | None, unit: Unit | None, **keys: str) -> Fact:
    return Fact(
        label="",
        text=text,
        file="analyst-iv-diagnose",
        location=make(kind, **keys),
        trust="computed",
        value=value,
        unit=unit,
    )


DAU = "Daily active players"
D1 = "D1 retention of installs"
WHERE = {"metric": DAU, "win": "W1", "seg": "all"}
RETAINED = {"metric": D1, "win": "W1", "age": "1", "seg": "all"}
IOS = {"metric": DAU, "win": "W1", "dim": "platform", "seg": "platform=iOS"}
ANDROID = {**IOS, "seg": "platform=Android"}
TIER = {"metric": DAU, "win": "W1", "dim": "tier", "seg": "tier=2"}
WINDOWS = "base 2026-11-16..2026-11-22 (2026-W47); current 2026-11-23..2026-11-29 (2026-W48)"
EVENT = "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update"
FAMILIES = build_ledger(
    [
        family("movement", "-7.99", -7.99, "percent", stat="change_pct", **WHERE),  # E1
        family("movement", "5688.7", 5688.7, None, stat="base", **WHERE),  # E2
        family("movement", "5234.4", 5234.4, None, stat="current", **WHERE),  # E3
        family("split", "-12.07", -12.07, "percent", stat="own_change_pct", **IOS),  # E4
        family("split", "2.08", 2.08, "percent", stat="own_change_pct", **ANDROID),  # E5
        family("window", WINDOWS, None, None, win="W1", stat="dates"),  # E6
        family("event", EVENT, None, None, ev="ev5", stat="description"),  # E7
        # E8, a dimension whose value is the digit-only name 2
        family("split", "-3.10", -3.1, "percent", stat="own_change_pct", **TIER),
        family("movement", "-0.020800", -0.0208, "pp", stat="change_pp", **RETAINED),  # E9
        family("retention", "-0.039200", -0.0392, "pp", stat="newcombe_low", **RETAINED),  # E10
        family("retention", "-0.002400", -0.0024, "pp", stat="newcombe_high", **RETAINED),  # E11
        family("retention", "95.0", 95.0, "percent", stat="interval_level", **RETAINED),  # E12
        Fact(  # E13, the brief
            label="",
            text="Daily active players fell 8% week over week, and iOS looks worst.",
            file="brief.md",
            location="paragraph 2",
            trust="parsed",
        ),
        Fact(  # E14, a header line
            label="metric",
            text="Daily active players",
            file="header.md",
            location="line 1",
            trust="parsed",
        ),
        Fact(  # E15, another paragraph of the brief
            label="",
            text="The dashboard was checked twice.",
            file="brief.md",
            location="paragraph 3",
            trust="parsed",
        ),
        # E16, an event whose id is a number
        family(
            "event",
            "7 | 2026-11-19 | release | all | Release 12: bug fixes",
            None,
            None,
            ev="7",
            stat="description",
        ),
        Fact(  # E17, a paragraph of the brief with a quotation of exactly eight characters
            label="",
            text="iOS fell 12% last week.",
            file="brief.md",
            location="paragraph 4",
            trust="parsed",
        ),
        # E18, a metric whose name holds a figure
        family(
            "movement",
            "-0.020800",
            -0.0208,
            "pp",
            stat="change_pp",
            metric="Day 1 retention",
            win="W1",
            age="1",
            seg="all",
        ),
    ]
)


def lines_of(
    text: str, cites: tuple[str, ...], section: str = "conclusions", **fields: Any
) -> list[str]:
    """The lines for one sentence of these families. It stands in `conclusions`, where a sentence
    needs no figure, unless the row says another section."""
    return lines(sentence(text=text, cites=cites, section=section, **fields), ledger=FAMILIES)


def assert_lines_of(found: list[str], expected: list[str]) -> None:
    """One line for each expected opening, in order: the code, the place and the phrase."""
    assert len(found) == len(expected), found
    for line, opening in zip(found, expected, strict=True):
        assert line.startswith(opening), line


DIRECTION = [
    *[
        pytest.param(f"Daily active players {word} 7.99%.", ("E1",), [], id=f"{word}-over-a-fall")
        for word in ("fell", "dropped", "lost", "down", "fell by")
    ],
    *[
        pytest.param(f"Android {word} 2.08%.", ("E5",), [], id=f"{word}-over-a-rise")
        for word in ("rose", "gained", "up", "rose by")
    ],
    pytest.param(
        "Daily active players fell 7.99% from 5,688.7 to 5,234.4.",
        ("E1", "E2", "E3"),
        [],
        id="the-figures-after-from-and-to-are-compared-as-written",
    ),
    pytest.param(
        "Daily active players were 7.99% below the base.",
        ("E1",),
        [],
        id="below-reads-the-figure-before-it",
    ),
    pytest.param(
        "Android fell +2.08%.", ("E5",), [], id="a-figure-with-a-plus-sign-is-compared-as-written"
    ),
    pytest.param(
        "Daily active players had a markdown 7.99%.",
        ("E1",),
        ["[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding"],
        id="a-word-that-ends-in-a-direction-word-is-not-one",
    ),
    pytest.param(
        "Daily active players fell -7.99% and rose -7.99%.",
        ("E1",),
        [],
        id="a-signed-figure-is-compared-as-written",
    ),
    *[
        pytest.param(
            f"Daily active players {word} 7.99%.",
            ("E1",),
            [f"[D2] S1: direction: '{word}' reads 7.99% as a rise, but E1 holds -7.99, which is"],
            id=f"{word}-over-a-fall-is-refused",
        )
        for word in ("rose", "gained", "up")
    ],
    *[
        pytest.param(
            f"Android {word} 2.08%.",
            ("E5",),
            [f"[D2] S1: direction: '{word}' reads 2.08% as a fall, but E5 holds 2.08, which is"],
            id=f"{word}-over-a-rise-is-refused",
        )
        for word in ("fell", "dropped", "lost", "down")
    ],
    pytest.param(
        "Daily active players were 7.99% above the base.",
        ("E1",),
        ["[D2] S1: direction: 'above' reads 7.99% as a rise, but E1 holds -7.99"],
        id="above-reads-the-figure-before-it",
    ),
    pytest.param(
        "Daily active players rose by 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'rose' reads 7.99% as a rise"],
        id="a-direction-word-with-by-is-read",
    ),
    pytest.param(
        "Daily active players fell below 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'below', but E1 writes it without a hedge"],
        id="below-before-a-figure-is-a-hedge-and-a-fall",
    ),
    pytest.param(
        "Android was above 2.08%.",
        ("E5",),
        ["[D4] S1: hedge: 2.08% is written with 'above', but E5 writes it without a hedge"],
        id="above-before-a-figure-is-a-hedge-and-a-rise",
    ),
    pytest.param(
        "Daily active players were above 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'above' reads 7.99% as a rise, but E1 holds -7.99"],
        id="above-before-a-figure-reads-it-as-a-rise",
    ),
    pytest.param(
        "Daily active players fell by about 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'about', but E1 writes it without a hedge"],
        id="a-hedge-after-by-is-the-hedge-of-the-figure",
    ),
    pytest.param(
        "Daily active players rose by about 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'rose' reads 7.99% as a rise"],
        id="a-direction-word-with-by-and-a-hedge-is-read",
    ),
    pytest.param(
        "Daily active players fell 7.98%.",
        ("E1",),
        ["[D2] S1: figure: 7.98% is not -7.99 (E1) at the stated rounding"],
        id="a-wrong-figure-after-the-right-word-is-a-wrong-figure",
    ),
    pytest.param(
        "Daily active players fell 7.98%.",
        ("E1", "E1"),
        ["[D2] S1: figure: 7.98% is not -7.99 (E1) at the stated rounding"],
        id="an-entry-cited-twice-is-read-once",
    ),
    pytest.param(
        "The change was 7.99%.",
        ("E1",),
        ["[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding; E1 is negative: "],
        id="an-unsigned-figure-with-no-direction-word-is-compared-as-written",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), DIRECTION)
def test_D2_an_unsigned_figure_after_a_direction_word_is_a_magnitude_of_that_direction(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


PERIOD = "[D2] S1: period token: {} is not written in the text of any cited entry; "
PERIODS = [
    pytest.param(
        "In 2026-w48 the base was 2026-11-16..2026-11-22.",
        ("E6",),
        [],
        id="a-lower-case-week-and-a-range",
    ),
    pytest.param(
        "In 2026-w49 mean daily active players were 5,234.4.",
        ("E3", "E6"),
        [PERIOD.format("2026-w49") + "write it as a cited entry does"],
        id="a-lower-case-week-that-no-cited-entry-writes",
    ),
    pytest.param(
        "In 2026-W48 mean daily active players were 5,234.4.",
        ("E3",),
        [
            PERIOD.format("2026-W48") + "it is written in E6, which the sentence does not cite; "
            "cite that entry (the window entry for a window), or change the period"
        ],
        id="a-week-of-a-window-that-is-not-cited",
    ),
    pytest.param(
        "The base was 2026-11-16..2026-11-22.",
        ("E3",),
        [PERIOD.format("2026-11-16..2026-11-22") + "it is written in E6, which the sentence"],
        id="a-range-of-a-window-that-is-not-cited-is-said-once",
    ),
    pytest.param(
        "In 2026-W49 mean daily active players were 5,234.4.",
        ("E3", "E6"),
        [PERIOD.format("2026-W49") + "write it as a cited entry does"],
        id="a-week-no-cited-entry-writes",
    ),
    pytest.param(
        "The base was 2026-11-16..2026-11-23.",
        ("E6",),
        [PERIOD.format("2026-11-16..2026-11-23") + "write it as a cited entry does"],
        id="a-range-that-no-cited-entry-writes-though-it-holds-both-dates",
    ),
    pytest.param(
        "The current window began on 2026-11-24.",
        ("E6",),
        ["[D2] S1: period token: 2026-11-24 is not 2026-11-16 (E6), 2026-11-22 (E6), 2026-11-23"],
        id="a-date-no-cited-entry-holds",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), PERIODS)
def test_D2_a_week_a_range_and_a_date_are_taken_out_and_must_be_written_by_a_cited_entry(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


FIGURE = "[D2] S1: figure: "
NAMES = [
    pytest.param("iOS 3.4 is dated 2026-11-19.", ("E7",), [], id="an-event-name-with-a-figure"),
    pytest.param("ios 3.4 is dated 2026-11-19.", ("E7",), [], id="the-name-ignores-case"),
    pytest.param(
        "iOS 3.4 is dated 2026-11-19.",
        ("E3",),
        [FIGURE + "3.4 is not 5234.4 (E3)", "[D2] S1: period token: 2026-11-19 is not"],
        id="an-event-name-that-no-cited-entry-holds-is-a-figure",
    ),
    pytest.param(
        "iOS 3.41 is dated 2026-11-19.",
        ("E7",),
        [FIGURE + "3.41 is not a figure of any cited entry"],
        id="a-longer-name-is-another-name",
    ),
    pytest.param(
        "biOS 3.4 is dated 2026-11-19.",
        ("E7",),
        [FIGURE + "3.4 is not a figure of any cited entry"],
        id="a-name-inside-a-longer-word-is-no-name",
    ),
    pytest.param(
        "The count was 3.",
        ("E7",),
        [FIGURE + "3 is not a figure of any cited entry; quote the figure as the evidence"],
        id="the-3-of-an-event-name-is-no-figure-of-its-description",
    ),
    pytest.param(
        "iOS fell 12.07% in Daily active players.", ("E4",), [], id="a-metric-and-a-segment-value"
    ),
    pytest.param(
        "Release 12 is dated 2026-11-19.", ("E16",), [], id="an-event-name-of-digits-after-a-word"
    ),
    pytest.param(
        "The count was 7.",
        ("E16",),
        [FIGURE + "7 is not a figure of any cited entry"],
        id="the-id-of-an-event-is-no-figure-of-its-description",
    ),
    pytest.param("Tier `2` fell 3.10%.", ("E8",), [], id="a-digit-only-name-between-backticks"),
    pytest.param(
        "Tier 2 fell 3.10%.",
        ("E8",),
        [FIGURE + "2 is not -3.10 (E8) at the stated rounding"],
        id="a-digit-only-name-with-no-backticks-is-a-figure",
    ),
    pytest.param(
        "Tier `3` fell 3.10%.",
        ("E8",),
        [FIGURE + "3 is not -3.10 (E8) at the stated rounding"],
        id="a-digit-only-name-that-no-cited-entry-holds-is-a-figure",
    ),
    pytest.param(
        "Tier `2` fell 12.07%.",
        ("E4",),
        [FIGURE + "2 is not -12.07 (E4) at the stated rounding"],
        id="a-digit-only-name-of-an-entry-that-is-not-cited-is-a-figure",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), NAMES)
def test_D2_the_names_that_a_cited_entry_holds_are_taken_out_and_the_others_are_figures(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


INTERVAL = (
    "The Newcombe interval of the -2.08 pp change in D1 retention of installs is {} "
    "at the 95% level."
)
INTERVALS = [
    pytest.param("-3.92 to -0.24 pp", [], id="the-unit-written-once-is-the-unit-of-both"),
    pytest.param(
        "-3.92 to -0.24%",
        [FIGURE + "-3.92 is not ", FIGURE + "-0.24% is not "],  # both ends are percent, not pp
        id="the-unit-of-the-second-end-is-the-unit-of-both",
    ),
    pytest.param(
        "-3.92 pp to -0.24%",
        [FIGURE + "-3.92 pp to -0.24% writes a different unit at each end"],
        id="two-units-are-refused-once-for-the-two-ends",
    ),
]


@pytest.mark.parametrize(("interval", "expected"), INTERVALS)
def test_D2_the_unit_written_once_after_the_second_end_of_an_interval_is_the_unit_of_both(
    interval: str, expected: list[str]
) -> None:
    # E9 is the change, E10 and E11 the ends and E12 the level
    found = lines_of(INTERVAL.format(interval), ("E9", "E10", "E11", "E12"))
    assert_lines_of(found, expected)


AGES = [
    pytest.param("D1 retention fell 2.08 pp.", ("E9",), [], id="D1-is-no-figure"),
    pytest.param("Wk2 retention fell 2.08 pp.", ("E9",), [], id="Wk2-is-no-figure"),
    pytest.param("1-day retention fell 2.08 pp.", ("E9",), [], id="N-day-is-left-to-D19"),
    pytest.param(
        "Day-1 retention fell 2.08 pp.",
        ("E9",),
        [FIGURE + "1 is not -0.020800 (E9) at the stated rounding"],
        id="Day-1-is-the-figure-1",
    ),
    pytest.param(
        "Day 1 retention fell 2.08 pp.",
        ("E9",),
        [FIGURE + "1 is not -0.020800 (E9) at the stated rounding"],
        id="day-1-is-the-figure-1",
    ),
    pytest.param(
        "Day 1 retention fell 2.08 pp.",
        ("E18",),
        [],
        id="a-metric-that-a-cited-entry-holds-is-a-name",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), AGES)
def test_D2_an_age_written_D_n_is_no_figure_and_day_1_is_the_figure_1(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


def test_D3_parsed_entries_may_be_cited_by_a_premise_sentence_only() -> None:
    brief = 'The brief says "fell 8% week over week".'
    assert lines_of(brief, ("E13",), section="premise") == []
    outside = "[D3] S1: parsed entry outside the premise: E13 (paragraph 2) is a brief paragraph"
    for section in ("what_moved", "range", "where", "coincides", "conclusions"):
        # the quotation is the brief's words in the premise only: elsewhere it is read
        found = lines_of(brief, ("E13",), section=section)
        assert len(found) == 2, (section, found)
        assert found[0].startswith(outside), section
        assert found[1].startswith("[D2] S1: direction: 'fell' reads 8% as a fall"), section
    header = lines_of("The metric is Daily active players.", ("E14", "E1"), section="where")
    assert header[0].startswith("[D3] S1: parsed entry outside the premise: E14 (line 1) is")
    cites = ("E13", "E14", "E15", "E1")
    many = lines_of("The metric is Daily active players.", cites, section="where")
    assert "E13 (paragraph 2), E14 (line 1), E15 (paragraph 3) is" in many[0]


QUOTES = [
    pytest.param(
        'The brief says "fell 8% week over week".', ("E13",), [], id="a-verbatim-quotation"
    ),
    pytest.param(
        "The brief says \N{LEFT DOUBLE QUOTATION MARK}Fell 8% week over  week"
        "\N{RIGHT DOUBLE QUOTATION MARK}.",
        ("E13",),
        [],
        id="curly-marks-case-and-spacing-are-no-difference",
    ),
    pytest.param(
        "The brief says fell 8% week over week.",
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall, but E13 holds 8%, which is a rise"],
        id="the-same-words-without-quotation-marks-are-read",
    ),
    pytest.param(
        'The brief says "fell 9% week over week".',
        ("E13",),
        [FIGURE + "9% is not 8% (E13) at the stated rounding"],
        id="a-quotation-that-is-not-verbatim-is-read",
    ),
    pytest.param(
        'The brief says "fell 8%".',
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall"],
        id="a-quotation-under-eight-characters-is-read",
    ),
    pytest.param(
        'The brief says " fell 8% ".',
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall"],
        id="the-spaces-in-the-marks-are-not-counted",
    ),
    pytest.param(
        'The brief says "fell 12%".',
        ("E17",),
        [],
        id="a-quotation-of-eight-characters-is-not-read",
    ),
    pytest.param(
        'The brief says "fell 8% week over week".',
        ("E15",),
        [FIGURE + "8% is not a figure of any cited entry"],
        id="a-quotation-of-a-paragraph-that-the-sentence-does-not-cite-is-read",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), QUOTES)
def test_D3_a_verbatim_quotation_of_a_cited_brief_paragraph_is_not_read_in_the_premise(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites, section="premise"), expected)


NO_FIGURE = "[D2] S1: no figure: the sentence writes no figure or date that a cited entry holds"
NO_FIGURES = [
    pytest.param("what_moved", "describes", "iOS fell 12.07%.", ("E4",), [], id="a-figure"),
    pytest.param(
        "where", "describes", "The window ran 2026-11-23..2026-11-29.", ("E6",), [], id="a-period"
    ),
    pytest.param(
        "where", "describes", "The window began on 2026-11-23.", ("E6",), [], id="a-date"
    ),
    *[
        pytest.param(
            section,
            kind,
            "Android stays about where it was.",
            ("E5",),
            [NO_FIGURE],
            id=f"none-in-{section}-{kind}",
        )
        for section, kind in (
            ("what_moved", "describes"),
            ("range", "describes"),
            ("where", "describes"),
            ("where", "accounts"),
        )
    ],
    pytest.param(
        "conclusions",
        "describes",
        "Android stays about where it was.",
        ("E5",),
        [],
        id="none-needed-in-another-section",
    ),
    pytest.param(
        "where",
        "coincides",
        "Android stays about where it was.",
        ("E5",),
        [],
        id="none-needed-in-another-kind",
    ),
    pytest.param(
        "where",
        "describes",
        "Android fell 2.08%.",
        ("E5",),
        ["[D2] S1: direction: 'fell' reads 2.08% as a fall, but E5 holds 2.08"],
        id="a-figure-of-the-wrong-direction-is-held-all-the-same",
    ),
    pytest.param(
        "what_moved",
        "describes",
        "Daily active players fell about 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'about', but E1 writes it without a hedge"],
        id="a-figure-of-the-wrong-hedge-is-held-all-the-same",
    ),
    *[
        pytest.param(
            "where",
            "describes",
            f"iOS is the only platform that {word}.",
            ("E4",),
            [],
            id=f"the-enumeration-that-{word}-needs-none",
        )
        for word in ("fell", "rose")
    ],
    pytest.param(
        "range",
        "describes",
        "The change cannot be judged: history too short.",
        ("E3",),
        [],
        id="the-registered-phrase-needs-none",
    ),
    pytest.param(
        "where",
        "describes",
        "Android fell 9.99%.",
        ("E5",),
        [FIGURE + "9.99% is not 2.08 (E5)", NO_FIGURE],
        id="a-wrong-figure-holds-nothing",
    ),
]


@pytest.mark.parametrize(("section", "kind", "text", "cites", "expected"), NO_FIGURES)
def test_D2_a_sentence_of_what_moved_range_and_where_writes_a_figure_or_date_a_cited_entry_holds(
    section: str, kind: str, text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites, section=section, kind=kind), expected)


def test_D2_a_quantity_in_words_is_refused_whatever_it_counts() -> None:
    spelled = "[D2] S1: spelled quantity: '{}' is a quantity written in words"
    found = lines_of("Two data checks could not be run.", ("E1",))
    assert_lines_of(found, [spelled.format("Two data checks")])
    assert lines_of("Daily active players fell 7.99%, one hypothesis for it.", ("E1",)) == []
    assert lines_of("A change of -7.99%, which is one of 6 listed events.", ("E1",))[0].startswith(
        FIGURE + "6 is not"
    )
