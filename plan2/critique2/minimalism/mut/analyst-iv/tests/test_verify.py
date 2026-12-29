import pytest

from analyst_iv.ledger import Ledger
from analyst_iv.verify import Sentence, numbers_in, verify


def make_ledger(verdict="clear", readable=True, guardrail_breach=False):
    ledger = Ledger()
    ledger.add(key="referee.verdict", label="verdict", value=verdict, source="r", trust="computed")
    ledger.add(
        key="effect.readable", label="readable", value=readable, source="r", trust="computed"
    )
    ledger.add(
        key="assigned.control", label="n", value=2824, unit="players", source="r", trust="computed"
    )
    ledger.add(key="effect.b.difference", label="diff", value=-0.125, source="r", trust="computed")
    ledger.add(
        key="effect.b.relative_difference",
        label="rel",
        value=0.042,
        unit="ratio",
        source="r",
        trust="computed",
    )
    ledger.add(
        key="effect.b.adjusted_p_value", label="p", value=0.01, source="r", trust="computed"
    )
    ledger.add(
        key="chart.share", label="share", value=7, source="chart.png", trust="read-from-image"
    )
    ledger.add(
        key="finding.blocker.RES-001",
        label="SRM",
        value="Sample ratio mismatch",
        source="r",
        trust="computed",
    )
    ledger.add(key="effect.c.difference", label="diff", value=0.125, source="r", trust="computed")
    ledger.add(
        key="guardrail.crash.adjusted_p_value", label="p", value=0.01, source="r", trust="computed"
    )
    ledger.add(
        key="effect.c.adjusted_p_value", label="p", value=False, source="r", trust="computed"
    )
    if guardrail_breach:  # appended last so E1-E11 keep their ids
        ledger.add(
            key="finding.warning.RES-004",
            label="guardrail",
            value="Guardrail breached",
            source="r",
            trust="computed",
        )
    return ledger  # ids: E1 verdict, E2 readable, E3 n, E4 diff, E5 rel, E6 p, E7 image, E8 finding
    # E9 +0.125 diff, E10 non-effect p, E11 bool p


def obs(text, *cites, **extra):
    return Sentence(section="observations", text=text, cites=cites, **extra)


def rec(text, *cites, action="ship"):
    return Sentence(section="recommendations", text=text, cites=cites, action=action)


COVER = obs("RES-001 flags a sample ratio mismatch.", "E8")
INVALID = {"verdict": "invalid", "readable": False}


def test_a_clean_report_passes():
    sentences = [
        COVER,
        obs("The control arm had 2,824 players.", "E3"),
        obs("The difference was −0.125.", "E4"),
        obs("The relative lift was 4.2%.", "E5"),
        obs("The chart shows 7 (from image).", "E7"),
        Sentence(section="reasons", text="Arms differ in size.", cites=("E8",), kind="supported"),
        Sentence(section="reasons", text="Bucketing may be skewed.", cites=("E8",),
                 kind="hypothesis", test="Compare assignment counts by day."),
        Sentence(section="recommendations", text="Ship it.", cites=("E6",), action="ship"),
    ]
    assert verify(sentences, make_ledger()) == []


@pytest.mark.parametrize(
    ("rule", "sentence", "ledger_kwargs"),
    [
        ("V1", obs("The control arm had 2,824 players.", "E99"), {}),
        ("V1", obs("The control arm had 2,824 players."), {}),
        ("V2", obs("The control arm had 2,825 players.", "E3"), {}),
        ("V2", obs("The relative lift was 4.2.", "E5"), {}),          # ratio needs the % sign
        ("V3", obs("The chart shows 7.", "E7"), {}),                  # image number, not flagged
        ("V3", Sentence(section="conclusions", text="Share is 7 (from image).", cites=("E7",)), {}),
        ("V4", Sentence(section="reasons", text="Because.", cites=("E7",), kind="supported"), {}),
        ("V4", Sentence(section="reasons", text="Maybe.", cites=("E8",), kind="hypothesis"), {}),
        ("V4", Sentence(section="reasons", text="Maybe.", cites=("E8",)), {}),
        ("V5", obs("The variant caused the drop.", "E8"),
         {"verdict": "invalid", "readable": False}),
        ("V6", obs("About 2,824 players joined.", "E3"), {}),
        ("V7", Sentence(section="recommendations", text="Ship.", cites=("E6",), action="ship"),
         {"verdict": "invalid", "readable": False}),
        ("V7", Sentence(section="recommendations", text="Ship.", cites=("E3",), action="ship"), {}),
        ("V7", Sentence(section="recommendations", text="Ship.", cites=("E6",), action="ship"),
         {"verdict": "caution", "guardrail_breach": True}),
        # review fix round 1
        ("V2", obs("The difference was .9.", "E4"), {}),
        ("V2", obs("The difference was -.9.", "E4"), {}),
        ("V2", obs("Control had 2824k players.", "E3"), {}),
        ("V2", obs("The control arm had 28,24 players.", "E3"), {}),
        ("V2", obs("The difference was –0.125.", "E9"), {}),          # en dash
        ("V2", obs("The difference was —0.125.", "E9"), {}),          # em dash
        ("V6", obs("The difference was about −0.125.", "E4"), {}),
        ("V6", obs("The lift was about –4.2%.", "E5"), {}),
        ("V6", obs("The lift was approx. 4.2%.", "E5"), {}),
        ("V6", obs("The lift was approx 4.2%.", "E5"), {}),
        ("V6", obs("The lift was ≈4.2%.", "E5"), {}),
        ("V6", obs("It was roughly a 4.2% gain.", "E5"), {}),
        ("V5", obs("The variant resulted in the drop.", "E4"), INVALID),
        ("V5", obs("The drop was due to a bucketing bug.", "E4"), INVALID),
        ("V5", obs("Players left because of the new shop.", "E4"), INVALID),
        ("V5", obs("Variants like this cause churn.", "E4"), INVALID),
        ("V5", obs("Variants like this drive churn.", "E4"), INVALID),
        ("V5", obs("Variants like this lead to churn.", "E4"), INVALID),
        ("V5", obs("The variant caused the lift.", "E8"), {}),          # no randomised evidence
        ("V7", rec("Ship.", "E10"), {}),                                # p is not an effect
        ("V7", rec("Ship.", "E11"), {}),                                # bool p
        ("V7", rec("Ship the variant now.", "E6", action="investigate"), INVALID),
        ("V7", Sentence(section="conclusions", text="The variant should ship.", cites=("E6",)),
         INVALID),
        ("V4", obs("Arms differ.", "E8", kind="supported"), {}),
        ("V4", obs("Arms differ.", "E8", action="hold"), {}),
        ("V4", Sentence(section="recommendations", text="Wait.", cites=("E8",)), {}),
        # review fix round 3
        ("V6", obs("It was about an 11% gain.", "E5"), {}),
        ("V6", obs("The lift was approx.4.2%.", "E5"), {}),
        # review fix round 4
        ("V7", Sentence(section="conclusions", text="The variant should be shipped.",
                        cites=("E6",)), INVALID),
        ("V7", Sentence(section="conclusions", text="The variant should be launched.",
                        cites=("E6",)), INVALID),
        ("V7", Sentence(section="conclusions", text="It should be rolled out to all players.",
                        cites=("E6",)), INVALID),
        ("V5", obs("The cause of the drop was the variant.", "E4"), INVALID),
        ("V5", obs("The variant is a cause of churn.", "E4"), INVALID),
        ("V5", obs("The likely cause is a bucketing bug.", "E8"), INVALID),
    ],
)
def test_each_rule_catches_its_violation(rule, sentence, ledger_kwargs):
    problems = verify([COVER, sentence], make_ledger(**ledger_kwargs))
    assert rule in {p.rule for p in problems}


@pytest.mark.parametrize("text", ["Do not ship until SRM is fixed.", "We should not ship yet."])
def test_negated_ship_wording_is_not_a_ship(text):
    problems = verify([COVER, rec(text, "E8", action="hold")], make_ledger(**INVALID))
    assert "V7" not in {p.rule for p in problems}


@pytest.mark.parametrize(
    ("text", "cite"),
    [
        ("The test launched on 2026-11-01.", "E8"),
        ("The variant shipped to half of players.", "E8"),
        ("The variant was rolled out to 2,824 players.", "E3"),
        ("The variant has been shipped to 10% of players.", "E8"),  # V7 only; 10% not checked
        ("The variant had been launched before the test.", "E8"),
        ("It has been launched on 2026-11-01.", "E8"),
        ("The variant was being rolled out to 2,824 players.", "E3"),
    ],
)
def test_launch_history_is_not_a_ship(text, cite):
    problems = verify([COVER, obs(text, cite)], make_ledger())
    assert "V7" not in {p.rule for p in problems}


def test_the_noun_cause_is_not_causal():
    problems = verify([COVER, obs("The root cause is unknown.", "E8")], make_ledger())
    assert "V5" not in {p.rule for p in problems}


def test_a_dash_between_numbers_is_a_range():
    assert numbers_in("Days 1 – 7") == ["1", "7"]
    assert numbers_in("2,824 – 2,900") == ["2,824", "2,900"]


def test_a_hypothesis_may_name_an_untested_cause():
    hypothesis = Sentence(section="reasons", text="The likely cause is a bucketing bug.",
                          cites=("E8",), kind="hypothesis", test="Compare assignment by day.")
    problems = verify([COVER, hypothesis], make_ledger(**INVALID))
    assert "V5" not in {p.rule for p in problems}


@pytest.mark.parametrize(
    ("text", "cite"),
    [
        ("The lift — 4.2% — was small.", "E5"),
        ("The control arm — 2,824 players — was large.", "E3"),
    ],
)
def test_a_spaced_dash_is_punctuation_not_a_minus(text, cite):
    problems = verify([COVER, obs(text, cite)], make_ledger())
    assert "V2" not in {p.rule for p in problems}


def test_causal_wording_is_fine_when_the_data_is_valid():
    problems = verify([COVER, obs("The variant caused the lift.", "E4")], make_ledger())
    assert "V5" not in {p.rule for p in problems}


def test_a_blocker_that_is_never_mentioned_is_reported_for_the_whole_report():
    problems = verify([obs("The control arm had 2,824 players.", "E3")], make_ledger())
    assert [(p.index, p.rule) for p in problems] == [(None, "V8")]
