import pytest

from analyst_iv.ledger import Ledger
from analyst_iv.verify import Sentence, verify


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
    if guardrail_breach:  # appended last so E1-E8 keep their ids
        ledger.add(
            key="finding.warning.RES-004",
            label="guardrail",
            value="Guardrail breached",
            source="r",
            trust="computed",
        )
    return ledger  # ids: E1 verdict, E2 readable, E3 n, E4 diff, E5 rel, E6 p, E7 image, E8 finding


def obs(text, *cites, **extra):
    return Sentence(section="observations", text=text, cites=cites, **extra)


COVER = obs("RES-001 flags a sample ratio mismatch.", "E8")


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
    ],
)
def test_each_rule_catches_its_violation(rule, sentence, ledger_kwargs):
    problems = verify([COVER, sentence], make_ledger(**ledger_kwargs))
    assert rule in {p.rule for p in problems}


def test_causal_wording_is_fine_when_the_data_is_valid():
    problems = verify([COVER, obs("The variant caused the lift.", "E8")], make_ledger())
    assert "V5" not in {p.rule for p in problems}


def test_a_blocker_that_is_never_mentioned_is_reported_for_the_whole_report():
    problems = verify([obs("The control arm had 2,824 players.", "E3")], make_ledger())
    assert [(p.index, p.rule) for p in problems] == [(None, "V8")]
