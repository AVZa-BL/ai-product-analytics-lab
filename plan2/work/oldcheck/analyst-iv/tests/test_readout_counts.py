"""Does a per-arm summary become a readout without a Referee verdict, end to end and offline?

The inputs go through the real door, the model is a replay or a stand-in that keeps what it
is asked, and the statistics are Referee's own counts-level functions. So what is looked at here
are the seams of the counts path: that the arms the mapping chose are the arms Referee counts, that
the verifier is given the gates of a readout without a verdict, that the sender's own figures are
withheld before the draft is asked for, and that nothing computed from a flagged sample ratio check,
and nothing the sender printed, reaches the report. The oracle is Referee itself: the test calls
`run_counts` on the same four numbers and looks for every number it returns, written the ways a
model or a reader would write it again, in readout.md and in every value of readout.json. Nothing
here needs a key or the network.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from analyst_iv import __version__
from analyst_iv.computed import computed_counts_facts
from analyst_iv.draft import SECTIONS
from analyst_iv.inputs import read_inputs
from analyst_iv.ledger import Ledger
from analyst_iv.proposers import Feedback, ProposerResponse, ReplayCall, ReplayProposer, Request
from analyst_iv.readout_counts import run_counts_readout
from analyst_iv.referee_bridge import CountsArm, CountsRun, RefereeRefusal, run_counts
from analyst_iv.repair import Attempt
from analyst_iv.report import (
    CAVEAT_TEXT,
    PLAYER_LEVEL_CHECKS,
    Readout,
    render_json,
    render_markdown,
)
from tests.docx_builder import docx_bytes
from tests.png_builder import png

ROOT = Path(__file__).resolve().parents[1]
BRIEF = ROOT / "examples" / "briefs" / "offer-summary.md"
TABLE = ROOT / "examples" / "summaries" / "offer-summary.csv"
MAP_REPLAY = ROOT / "examples" / "replays" / "offer-summary.map.json"
DRAFT_REPLAY = ROOT / "examples" / "replays" / "offer-summary.draft.json"
PARAGRAPHS = BRIEF.read_text(encoding="utf-8").strip().split("\n\n")
NO_VERDICT = "Counts-level readout: no Referee verdict."

# The worked example (the committed table), and a skewed split of the same
# kind of table in which the sender printed columns of their own: a rate (which agrees with the
# counts), an improvement (hedged, under a header that a spreadsheet wrapped) and a p value.
EXAMPLE = (
    CountsArm(name="control", units=24310, successes=1021),
    CountsArm(name="treatment", units=24150, successes=1111),
)
SKEWED = (
    CountsArm(name="control", units=997, successes=98),
    CountsArm(name="treatment", units=781, successes=83),
)
SKEWED_TABLE = (
    'arm,units,successes,rate,"improvement\n(vs control)",p_value\n'
    "control,997,98,9.83%,n/a,n/a\n"
    "treatment,781,83,10.63%,about 9.4%,0.0412\n"
)
RATES_TABLE = "arm,users,rate\ncontrol,997,9.83%\ntreatment,781,10.63%\n"
DASHBOARD = png(640, 480)
DASHBOARD_FIGURES = {
    "figures": [
        {"label": "Conversion rate (treatment)", "text": "11.9%", "region": "top-right card"}
    ],
    "unreadable": [],
}
# Every figure that the sender printed in the skewed run: three columns of the table and a card of
# the dashboard. None of them is in the brief.
PRINTED = ("9.83%", "10.63%", "9.4%", "0.0412", "11.9%")


# ----------------------------------------------------------------------------- builders


class Live:
    """A proposer that is no replay, so that its answers count as live ones, and that keeps every
    request it is sent. It answers from a replay, one call at a time."""

    def __init__(self, *calls: ReplayCall) -> None:
        self._replay = ReplayProposer(calls)
        self.requests: list[Request] = []

    def propose(self, request: Request, feedback: Feedback | None) -> ProposerResponse:
        self.requests.append(request)
        return self._replay.propose(request, feedback)

    @property
    def asked(self) -> list[str]:
        return [request.task for request in self.requests]


def committed(path: Path) -> dict[str, Any]:
    """The answer of the one call that a committed replay file holds."""
    (only,) = json.loads(path.read_text(encoding="utf-8"))["calls"]
    return only["answer"]


def call(task: Any, answer: dict[str, Any]) -> ReplayCall:
    return ReplayCall(task=task, text=json.dumps(answer))


def put(folder: Path, name: str, data: bytes | str) -> Path:
    path = folder / name
    path.write_bytes(data.encode() if isinstance(data, str) else data)
    return path


def sentence(section: str, text: str, cites: Sequence[str], **fields: Any) -> dict[str, Any]:
    return {
        "section": section,
        "text": text,
        "cites": list(cites),
        "from_image": False,
        "label": "none",
        "test": "",
        "claim": "descriptive",
        "action": "none",
        **fields,
    }


def at(ledger: Ledger, ref: str) -> str:
    """The id of the entry at a place: a cell (B2) or a paragraph (paragraph 5)."""
    found = [e.id for e in ledger if e.location == ref or e.location.startswith(f"{ref} (")]
    assert len(found) == 1, (ref, found)
    return found[0]


def labelled(ledger: Ledger, label: str) -> str:
    (found,) = [entry.id for entry in ledger if entry.label == label]
    return found


def read(values: tuple[str, str, str, str]) -> dict[str, Any]:
    """The committed answer for the committed table, with other numbers written for the same cells:
    the units and the successes of the control, then of the treatment."""
    answer = committed(MAP_REPLAY)
    for arm, (units, successes) in (("control", values[:2]), ("treatment", values[2:])):
        answer[arm]["units_value"], answer[arm]["successes_value"] = units, successes
    return answer


# ------------------------------------------------------ what a report must not say, by value


def leaves(node: Any) -> Iterator[Any]:
    """Every string and number of a parsed JSON document (the keys are not values)."""
    if isinstance(node, dict):
        for item in node.values():
            yield from leaves(item)
    elif isinstance(node, list):
        for item in node:
            yield from leaves(item)
    else:
        yield node


def comparison(run: CountsRun) -> set[float]:
    """Every number that the comparison of the two arms yields, as Referee returned it."""
    rates = (run.control_rate, run.treatment_rate)
    difference = run.difference
    return {
        *(value for rate in rates for value in (rate.rate, rate.ci_low, rate.ci_high)),
        difference.difference,
        difference.ci_low,
        difference.ci_high,
        difference.z_statistic,
        difference.p_value,
    }


def written(number: float) -> set[str]:
    """The ways a computed number is written again: with 4 or 6 significant digits, and a
    fraction as a percent or as percentage points with 1 or 2 decimals. A bare form shorter than
    5 characters is left out, because it would match any other number."""
    size = abs(number)
    forms = {f"{size:.4g}", f"{size:.6g}"}
    if size <= 1:
        for places in (1, 2):
            forms |= {f"{size * 100:.{places}f}%", f"{size * 100:.{places}f} pp"}
    return {form for form in forms if len(form) >= 5 or form.endswith(("%", " pp"))}


def printed_forms(figure: str) -> set[str]:
    """The ways a figure that the sender printed is written again: as written, without the percent
    sign, with a comma decimal, with a percent sign, as percent and as pp, a percent as a fraction
    and the reverse, and with a thousands separator."""
    value = Decimal(figure.removesuffix("%"))
    shifted = value / 100 if figure.endswith("%") else value * 100
    forms = {figure}
    for number in (value, shifted):
        text = format(number.normalize(), "f")
        forms |= {text, text.replace(".", ","), f"{text}%", f"{text} percent", f"{text} pp"}
        whole, _, fraction = text.partition(".")
        if len(whole) > 3:
            forms.add(f"{int(whole):,}" + (f".{fraction}" if fraction else ""))
    return forms


def seen(forms: set[str], numbers: set[float], markdown: str, report: Any) -> list[str]:
    """Which forms occur in the Markdown or in a string of the JSON, and which numbers occur as a
    number of the JSON (`ensure_ascii` writes a minus sign as \\uXXXX, so the JSON is read with
    json.loads and not scanned as text)."""
    found = {form for form in forms if form in markdown}
    for leaf in leaves(report):
        if isinstance(leaf, str):
            found |= {form for form in forms if form in leaf}
        elif isinstance(leaf, float):
            found |= {f"number {n!r}" for n in numbers if math.isclose(leaf, n, rel_tol=1e-9)}
    return sorted(found)


def block(markdown: str, name: str) -> str:
    """The lines of one section of the Markdown, without its heading."""
    lines = markdown.splitlines()
    start = lines.index(f"## {name}") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "\n".join(lines[start:end])


def headings(markdown: str) -> list[str]:
    return [line[3:] for line in markdown.splitlines() if line.startswith("## ")]


# ----------------------------------------------------------------------------- the example


def test_the_example_summary_becomes_a_readout_that_says_there_is_no_verdict() -> None:
    """Case (a): the committed brief, table and two replays, the whole way."""
    model = ReplayProposer.from_files([MAP_REPLAY, DRAFT_REPLAY])
    inputs = read_inputs([BRIEF, TABLE], model)
    attempts: list[Attempt] = []

    readout = run_counts_readout(inputs, model, on_attempt=attempts.append)

    # The arms the mapping chose are the arms Referee counted, the control first.
    counts, gates, kept = readout.counts, readout.gates, readout.kept
    assert counts is not None and counts.srm is not None and gates is not None and kept is not None
    assert (readout.status, readout.run, readout.dropped) == ("ok", None, ())
    assert readout.inputs == inputs.records
    assert (counts.control, counts.treatment, counts.allocation) == (*EXAMPLE, (0.5, 0.5))
    # The ledger holds the inputs and then Referee's 15 counts entries, which the draft cites; none
    # is withheld, because the check did not flag.
    assert Counter(entry.trust for entry in readout.ledger) == {"parsed": 11, "computed": 15}
    assert not any(entry.withheld for entry in readout.ledger)
    # Without a verdict nothing is said to cause anything, and nothing is said to ship.
    assert (gates.causal_allowed, gates.ship_allowed, gates.effect_withheld) == (False,) * 3
    assert {s.section for s in kept.sentences} == set(SECTIONS)
    assert {s.claim for s in kept.sentences} == {"descriptive"}
    assert {s.action for s in kept.sentences} == {None, "hold", "rerun"}
    # What was registered, with the quote of what a success is (only a withheld cite loses it).
    registered = {item.path: item for item in readout.registered}
    metric = registered["counts.metric"]
    cited = readout.ledger.get(metric.cites[0])
    assert cited is not None and metric.quote and metric.quote in cited.text
    assert readout.assumptions[0] == "control: the table calls it 'control'"
    # The model was asked for the map and then the draft, and the callback saw both.
    assert [(a.task, a.number) for a in attempts] == [("map", 1), ("draft", 1)]
    assert [log.task for log in readout.logs] == ["map", "draft"]
    assert readout.replay_origin == "hand-written"

    markdown = render_markdown(readout)
    assert markdown.splitlines()[2].startswith("OK:")
    assert NO_VERDICT in markdown.splitlines()[:5]
    assert headings(markdown) == [
        "Inputs",
        "Mapping",
        "No Referee verdict",
        "Observations",
        "Reasons",
        "Conclusions",
        "Recommendations",
        "What this does not tell you",
        "Provenance",
    ]
    verdictless = block(markdown, "No Referee verdict")
    for reference in ("chi-square 0.5283", "p 0.4673", "Not flagged", "4.20%", "+0.40 pp"):
        assert reference in verdictless  # the worked example
    for name, _ in PLAYER_LEVEL_CHECKS:
        assert f"- {name}: " in verdictless
    limits = block(markdown, "What this does not tell you")
    assert CAVEAT_TEXT["units_basis"] in limits and CAVEAT_TEXT["interval_method"] in limits
    assert CAVEAT_TEXT["small_counts"] not in limits
    provenance = block(markdown, "Provenance")
    assert f"- Analyst's IV {__version__}" in provenance
    assert f"- Referee {counts.referee_version}" in provenance

    report = json.loads(render_json(readout))
    assert report["referee"] is None and report["counts"]["control"]["units"] == 24310
    assert (report["gates"]["verdict"], report["gates"]["randomised"]) == ("none", None)
    assert report["verification"]["rules"] == [f"V{n}" for n in (*range(1, 8), 9)]  # no V8
    assert [entry["withheld"] for entry in report["ledger"]] == [False] * 26
    # The scans of the flagged run are not blind: each number of the comparison is found where an
    # unflagged report prints it, in the Markdown and as a number of the JSON, and the strings of
    # the JSON hold some of them too.
    for number in comparison(counts):
        assert seen(written(number), set(), markdown, {}), number
        assert seen(set(), {number}, "", report), number
    assert seen({form for n in comparison(counts) for form in written(n)}, set(), "", report)


def test_a_ship_or_causal_sentence_is_dropped_because_no_review_ran() -> None:
    """The draft replay with two sentences that a verdict would have to allow: the verifier is
    given the gates of a readout without a verdict."""
    answer = committed(DRAFT_REPLAY)
    first = len(answer["sentences"]) + 1
    answer["sentences"] += [
        sentence("recommendations", "Ship the new offer page to everyone.", ["E5"], action="ship"),
        sentence(
            "conclusions", "The new offer page led to more purchases.", ["E5"], claim="causal"
        ),
    ]
    model = ReplayProposer([call("map", committed(MAP_REPLAY)), call("draft", answer)])

    readout = run_counts_readout(read_inputs([BRIEF, TABLE], model), model, max_repairs=0)

    assert readout.status == "trimmed" and readout.kept is not None
    assert [(d.sentence.id, [p.code for p in d.problems]) for d in readout.dropped] == [
        (f"S{first}", ["V7"]),
        (f"S{first + 1}", ["V5", "V5"]),
    ]
    assert "(no_verdict)" in readout.dropped[0].problems[0].message
    assert [s.id for s in readout.kept.sentences] == [f"S{n}" for n in range(1, first)]


def test_an_arm_named_with_a_digit_may_be_named_in_a_sentence_of_a_per_arm_summary(
    tmp_path,
) -> None:
    """The mapping gives the verifier the names of the two arms, because a per-arm summary holds no
    place that names them: the digit of Variant 2 is no figure, and its count is still checked."""
    paths = [
        put(tmp_path, "brief.md", "\n\n".join(PARAGRAPHS).replace("treatment", "Variant 2") + "\n"),
        put(tmp_path, "summary.csv", TABLE.read_text().replace("treatment", "Variant 2")),
    ]
    ledger = read_inputs(paths, Live()).ledger
    units = at(ledger, "B3")
    answer = committed(MAP_REPLAY)
    answer["treatment"]["name"] = "Variant 2"
    draft = committed(DRAFT_REPLAY)
    draft["sentences"] += [
        sentence("observations", text, [units])
        for text in (
            "Variant 2 had 24150 units.",
            "The summary has 2 arms, control and Variant 2.",
            "Variant 2 had 24310 units.",
        )
    ]
    model = Live(call("map", answer), call("draft", draft))

    readout = run_counts_readout(read_inputs(paths, model), model, max_repairs=0)

    assert readout.kept is not None
    kept = [item.text for item in readout.kept.sentences]
    assert kept[-2:] == [
        "Variant 2 had 24150 units.",
        "The summary has 2 arms, control and Variant 2.",
    ]
    # The other arm's count is still no count of this one.
    assert [(d.sentence.text, [p.code for p in d.problems]) for d in readout.dropped] == [
        ("Variant 2 had 24310 units.", ["V2"])
    ]


# ----------------------------------------------------------------- the split that is stated

NINETY_TEN = "Assignment is random, 90/10 between control and treatment."


@pytest.mark.parametrize(
    ("split", "control", "treatment", "flagged"),
    [
        pytest.param(NINETY_TEN, (9000, 400), (1000, 50), False, id="a-split-the-table-follows"),
        pytest.param(NINETY_TEN, (1000, 50), (9000, 400), True, id="the-arms-came-out-reversed"),
        pytest.param(None, (9000, 400), (1000, 50), None, id="no-split-is-stated"),
    ],
)
def test_the_split_a_document_states_reaches_the_sample_ratio_check_in_the_order_of_the_arms(
    split: str | None,
    control: tuple[int, int],
    treatment: tuple[int, int],
    flagged: bool | None,
    tmp_path,
) -> None:
    """The seam between the mapping and Referee's check: a split that the brief states is handed
    over as the control's share first, nothing is checked when no document states one."""
    paragraphs = PARAGRAPHS[:4] if split is None else [*PARAGRAPHS[:4], split]
    paths = [
        put(tmp_path, "brief.md", "\n\n".join(paragraphs) + "\n"),
        put(
            tmp_path,
            "summary.csv",
            "arm,units,successes\n"
            f"control,{control[0]},{control[1]}\ntreatment,{treatment[0]},{treatment[1]}\n",
        ),
    ]
    ledger = read_inputs(paths, Live()).ledger
    answer = committed(MAP_REPLAY)
    for arm, row, (units, successes) in (("control", 2, control), ("treatment", 3, treatment)):
        answer[arm].update(
            units_cite=at(ledger, f"B{row}"),
            units_value=str(units),
            successes_cite=at(ledger, f"C{row}"),
            successes_value=str(successes),
        )
    answer["metric"]["cite"] = at(ledger, "paragraph 4")
    if split is None:
        answer["allocation"] = {"cite": "", "quote": ""}
    else:
        answer["allocation"] = {"cite": at(ledger, "paragraph 5"), "quote": split.rstrip(".")}
    draft = {
        "sentences": [
            sentence(
                "observations",
                f"The table gives {control[0]} units for control.",
                [at(ledger, "B2")],
            )
        ]
    }
    model = Live(call("map", answer), call("draft", draft))

    readout = run_counts_readout(read_inputs(paths, model), model, max_repairs=0)

    assert readout.counts is not None and readout.gates is not None
    check = readout.counts.srm
    if flagged is None:
        assert check is None
    else:
        assert check is not None
        assert dict(check.expected) == {"control": 9000.0, "treatment": 1000.0}
        assert (check.flagged, readout.gates.effect_withheld) == (flagged, flagged)


ARTICLE_SPLIT = "In each variant a 90/10 split was used between Variant B and the control."


@pytest.mark.parametrize(
    ("variant_a", "variant_b"),
    [
        pytest.param((2000, 180), (18000, 1700), id="the-second-arm-is-the-larger-one"),
        pytest.param((18000, 1700), (2000, 180), id="the-first-arm-is-the-larger-one"),
    ],
)
def test_an_article_after_a_role_word_is_no_arm_so_the_split_is_asked_not_checked(
    variant_a: tuple[int, int], variant_b: tuple[int, int], tmp_path
) -> None:
    """With the arms called Variant A and Variant B, the a of 'in each variant a 90/10 split' was
    read as the end of Variant A's name: the sample ratio check then ran against the wrong order,
    flagged a sound test and withheld its effect, or passed a true skew as the split the brief
    states. The sentence names one arm only, so it states no split that code reads: the run stops
    with a question before any statistic, whichever arm is the larger."""
    paragraphs = [*PARAGRAPHS[:2], "Variant A is the control.", PARAGRAPHS[3], ARTICLE_SPLIT]
    table = "arm,units,successes\n" + "".join(
        f"{name},{units},{successes}\n"
        for name, (units, successes) in (("Variant A", variant_a), ("Variant B", variant_b))
    )
    paths = [
        put(tmp_path, "brief.md", "\n\n".join(paragraphs) + "\n"),
        put(tmp_path, "summary.csv", table),
    ]
    ledger = read_inputs(paths, Live()).ledger
    answer = committed(MAP_REPLAY)
    for arm, name, row, (units, successes) in (
        ("control", "Variant A", 2, variant_a),
        ("treatment", "Variant B", 3, variant_b),
    ):
        answer[arm] = {
            **answer[arm],
            "name": name,
            "units_cite": at(ledger, f"B{row}"),
            "units_value": str(units),
            "successes_cite": at(ledger, f"C{row}"),
            "successes_value": str(successes),
        }
    answer["control_evidence"] = {
        "cite": at(ledger, "paragraph 3"),
        "quote": "Variant A is the control",
    }
    answer["metric"]["cite"] = at(ledger, "paragraph 4")
    answer["allocation"] = {"cite": at(ledger, "paragraph 5"), "quote": ARTICLE_SPLIT.rstrip(".")}
    sentences = [sentence("observations", "The table gives two arms.", [at(ledger, "B2")])]
    model = Live(call("map", answer), call("draft", {"sentences": sentences}))

    readout = run_counts_readout(read_inputs(paths, model), model, max_repairs=0)

    assert readout.status == "needs_answers"
    assert [(q.kind, q.path) for q in readout.questions] == [("unresolved", "counts")]
    assert "states no split that this tool reads" in readout.questions[0].text
    assert (readout.run, readout.counts, readout.gates) == (None, None, None)
    assert model.asked == ["map"]  # nothing was drafted
    markdown = render_markdown(readout)
    assert "FLAGGED" not in markdown and "Not flagged" not in markdown


# ----------------------------------------------------------------- a flagged sample ratio check


@dataclass(frozen=True)
class Skewed:
    """The flagged run: 997 and 781 against a 50/50 split, from a Word brief with a picture, a
    table that holds the sender's own rate, improvement and p value columns, and a dashboard."""

    readout: Readout
    model: Live  # what it was asked is kept
    ledger: Ledger  # as the door numbered it, before anything was withheld
    oracle: CountsRun  # Referee's own result, unredacted
    answer: dict[str, Any]  # the mapping the model gave


def skewed(folder: Path, *, success_in_a_cell: bool) -> Skewed:
    """What a success is comes from the improvement cell, a choice the checker allows (a cell's
    own text is evidence), or from the sentence of the brief. The model also works out the two
    rates and their difference itself, and cites a cell it may not."""
    paths = [
        put(folder, "brief.docx", docx_bytes(*PARAGRAPHS, pictures=1)),
        put(folder, "summary.csv", SKEWED_TABLE),
        put(folder, "dashboard.png", DASHBOARD),
    ]
    image = ReplayCall(
        task="image",
        text=json.dumps(DASHBOARD_FIGURES),
        image_sha256=hashlib.sha256(DASHBOARD).hexdigest(),
    )
    # The answers cite ids, so the ledger is numbered first, as the door will number it.
    ledger = read_inputs(paths, ReplayProposer([image])).ledger
    oracle = run_counts(*SKEWED, allocation=(0.5, 0.5))
    numbered = ledger.extended(computed_counts_facts(oracle))
    answer = committed(MAP_REPLAY)
    for arm, row, units, successes in (("control", 2, "997", "98"), ("treatment", 3, "781", "83")):
        answer[arm].update(
            units_cite=at(ledger, f"B{row}"),
            units_value=units,
            successes_cite=at(ledger, f"C{row}"),
            successes_value=successes,
            rate_cite=at(ledger, f"D{row}"),
        )
    if success_in_a_cell:  # the cell with the hedged improvement figure, quoted as it is written
        answer["metric"].update(cite=at(ledger, "E3"), quote="about 9.4%")
    else:
        answer["metric"]["cite"] = at(ledger, "paragraph 4")
    answer["allocation"]["cite"] = at(ledger, "paragraph 5")
    sample_ratio = [
        labelled(numbered, f"sample ratio check: {what}")
        for what in ("expected units, control", "chi-square", "degrees of freedom", "p value")
    ]
    draft = {
        "sentences": [
            sentence(
                "observations",
                "The sample ratio check expected 889 units in each arm and gave a chi-square of "
                "26.2407 with 1 degree of freedom and a p value of 3.014e-07.",
                sample_ratio,
            ),
            sentence("observations", "The table gives 997 units for control.", [at(ledger, "B2")]),
            sentence(  # the rates and their difference, worked out by the model from the cells
                "observations",
                "The control rate was 9.83% and the treatment rate 10.63%, a difference of 0.8 pp.",
                [at(ledger, ref) for ref in ("B2", "C2", "B3", "C3")],
            ),
            sentence(  # the sender's improvement cell, cited without its figure
                "observations",
                "The table also prints an improvement for the treatment arm.",
                [at(ledger, "E3")],
            ),
        ]
    }
    model = Live(image, call("map", answer), call("draft", draft))
    readout = run_counts_readout(read_inputs(paths, model), model, max_repairs=0)
    return Skewed(readout=readout, model=model, ledger=ledger, oracle=oracle, answer=answer)


@pytest.mark.parametrize(
    "success_in_a_cell",
    [
        pytest.param(True, id="a-success-said-by-a-cell"),
        pytest.param(False, id="a-success-said-by-the-brief"),
    ],
)
def test_a_flagged_check_withholds_what_code_computed_and_what_the_sender_printed(
    success_in_a_cell: bool, tmp_path
) -> None:
    """Case (b)."""
    run = skewed(tmp_path, success_in_a_cell=success_in_a_cell)
    readout, model, ledger, oracle = run.readout, run.model, run.ledger, run.oracle

    assert oracle.srm is not None and oracle.srm.flagged
    assert readout.status == "trimmed" and readout.kept is not None
    assert readout.gates is not None and readout.gates.effect_withheld
    # The model computed two rates and their difference (V2), and cited a cell it may not (V1).
    assert [(d.sentence.id, [p.code for p in d.problems]) for d in readout.dropped] == [
        ("S3", ["V2", "V2", "V2"]),
        ("S4", ["V1"]),
    ]
    assert [s.id for s in readout.kept.sentences] == ["S1", "S2"]
    assert model.asked == ["image", "map", "draft"]
    assert readout.replay_origin is None  # a stand-in for a live model: nothing was replayed
    # The ledger was withheld before the draft was asked for: the model was never shown a printed
    # figure (the map call had to read the cells, and did), and what it cited was refused.
    prompt = "\n".join(part["text"] for part in model.requests[-1].content)
    assert "WITHHELD" in prompt and not [figure for figure in PRINTED if figure in prompt]
    # The audit trail: what the door did not read, and every model call, in order.
    assert readout.assumptions[0] == "brief.docx: 1 picture(s) not read"
    assert [(log.task, log.subject) for log in readout.logs] == [
        ("image", "dashboard.png"),
        ("map", None),
        ("draft", None),
    ]

    markdown = render_markdown(readout)
    report = json.loads(render_json(readout))
    # A reader who stops at the first line is told that the check flagged and that no effect is
    # shown, and not that all is well.
    assert markdown.splitlines()[2] == (
        "Sample ratio check: FLAGGED. No effect is shown. 2 sentence(s) failed the checks after "
        "the repairs and are listed under Not supported; that is not a verdict on the experiment."
    )
    assert NO_VERDICT in markdown.splitlines()[:5]
    # The registered quote of what a success is would print the improvement figure: it is emptied
    # when its cite is withheld, and only then (the clauses of the brief are prose).
    registered = {item.path: item for item in readout.registered}
    metric, said = registered["counts.metric"], run.answer["metric"]
    assert metric.cites == (said["cite"],)
    assert metric.quote == ("" if success_in_a_cell else said["quote"])
    assert (f'Quote: "{metric.quote}"' in block(markdown, "Mapping")) is (not success_in_a_cell)
    assert registered["counts.allocation"].quote == "Assignment is random, 50/50"
    # Withheld: every cell the sender printed but the four counts, the arm names among them, and the
    # figure of the dashboard; blank in the JSON, with their ids, places and labels left.
    counted = {at(ledger, "B2"): "997", at(ledger, "C2"): "98"}
    counted |= {at(ledger, "B3"): "781", at(ledger, "C3"): "83"}
    sender_cells = ("A2", "A3", "D2", "D3", "E2", "E3", "F2", "F3", "top-right card")
    blank = {entry["id"] for entry in report["ledger"] if entry["withheld"]}
    assert blank == {at(ledger, ref) for ref in sender_cells}
    for entry in report["ledger"]:
        if entry["id"] in blank:
            assert (entry["text"], entry["value"]) == ("", None)
            assert entry["label"] and entry["location"]
    assert {e["id"]: e["text"] for e in report["ledger"] if e["id"] in counted} == counted
    # Neither a number that code computed nor a figure that the sender printed, in any form, in the
    # Markdown or anywhere in the JSON: the dropped sentences and the raw answers included.
    forms = {form for number in comparison(oracle) for form in written(number)}
    forms |= {form for figure in PRINTED for form in printed_forms(figure)}
    assert len(comparison(oracle)) == 11  # two rates with their intervals, the difference, z, p
    assert seen(forms, comparison(oracle), markdown, report) == []
    assert [d["sentence"]["text"] for d in report["dropped"]] == ["", ""]
    for task in report["attempts"]:
        for shown in task["attempts"]:
            assert re.fullmatch(r"withheld: sha256 [0-9a-f]{64}, \d+ characters", shown["answer"])
    # The scan can see each printed figure where it is not withheld: in the ledger the door made.
    for figure in PRINTED:
        assert seen(printed_forms(figure), set(), "", ledger.to_json()), figure


# ------------------------------------------------------------------------------ no statistic

NOTHING = {
    "name": "",
    "units_cite": "",
    "units_value": "",
    "successes_cite": "",
    "successes_value": "",
    "rate_cite": "",
    "key_cite": "",
}
RATES_ONLY = {  # a table of rates and a model that says so: nothing in it is a count
    "status": "missing",
    "note": "The table holds rates only.",
    "control": NOTHING,
    "treatment": NOTHING,
    "control_evidence": {"cite": "", "quote": ""},
    "key_evidence": {"cite": "", "quote": ""},
    "metric": {"successes_are": "unclear", "cite": "", "quote": ""},
    "allocation": {"cite": "", "quote": ""},
}


@pytest.mark.parametrize(
    ("table", "answer", "options", "question"),
    [
        pytest.param(
            RATES_TABLE,
            RATES_ONLY,
            {},
            ("missing", "counts"),
            id="rates-only",
        ),
        pytest.param(  # the model wrote 24301 where the cell says 24150, and no repair is allowed
            TABLE.read_text(encoding="utf-8"),
            read(("24310", "1021", "24301", "1111")),
            {"max_repairs": 0},
            ("unresolved", "counts"),
            id="a-wrong-cell-and-no-repair-round",
        ),
    ],
)
def test_a_gap_stops_with_a_question_before_any_statistic_runs(
    table: str,
    answer: dict[str, Any],
    options: dict[str, int],
    question: tuple[str, str],
    tmp_path,
    monkeypatch,
) -> None:
    """Case (c): what the mapping cannot settle is asked, and nothing runs after it."""

    def refuses(*args: object, **kwargs: object) -> None:
        raise AssertionError("Referee's counts functions ran on counts that were not settled")

    monkeypatch.setattr("analyst_iv.readout_counts.run_counts", refuses)
    model = Live(call("map", answer))  # a replay with no draft call: asking for one would fail
    paths = [
        put(tmp_path, "brief.docx", docx_bytes(*PARAGRAPHS, pictures=1)),
        put(tmp_path, "summary.csv", table),
    ]
    inputs = read_inputs(paths, model)

    readout = run_counts_readout(inputs, model, **options)

    assert readout.status == "needs_answers"
    assert (readout.inputs, readout.ledger.entries) == (inputs.records, inputs.ledger.entries)
    assert readout.assumptions == ("brief.docx: 1 picture(s) not read",)
    assert readout.replay_origin is None
    assert [(q.kind, q.path) for q in readout.questions] == [question]
    assert (readout.run, readout.counts, readout.gates, readout.kept) == (None, None, None, None)
    assert (readout.dropped, readout.registered, readout.referee_version) == ((), (), None)
    assert model.asked == ["map"]
    assert [log.task for log in readout.logs] == ["map"]
    assert NO_VERDICT in render_markdown(readout).splitlines()[:5]


def test_zero_successes_in_both_arms_is_refused_in_referees_words(tmp_path) -> None:
    table = put(tmp_path, "summary.csv", "arm,units,successes\ncontrol,1000,0\ntreatment,1000,0\n")
    model = Live(call("map", read(("1000", "0", "1000", "0"))))

    with pytest.raises(RefereeRefusal) as refused:
        run_counts_readout(read_inputs([BRIEF, table], model), model)

    assert (refused.value.stage, refused.value.header, refused.value.problems) == (
        "counts",
        "the counts cannot be tested",
        ("every unit has the same outcome, so nothing can be tested",),
    )
    assert model.asked == ["map"]  # nothing was drafted
