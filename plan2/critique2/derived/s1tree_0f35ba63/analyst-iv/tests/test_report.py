"""What the report prints, what it prints whatever the model wrote, and what it never prints.

A readout is built by hand around a real Referee run (tests/referee_runs.py) or a real call of
Referee's counts-level functions, rendered, and read the way a person or a program would read it.
Referee's own output is the oracle for what must be printed (every finding) and for what must
never be: an effect number of an invalid run, or of a flagged sample ratio check, which a scan
looks for by value in the Markdown and in every value of the JSON read back with json.loads. The
model's answers, the ledger and the attempts are hand-made. Nothing here needs a network or a key.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import os
import re
import unicodedata
from collections.abc import Callable, Iterator, Sequence
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from referee.rules import ALL_RULES, RESULTS_RULES

from analyst_iv.draft import DraftReport, Dropped, Sentence
from analyst_iv.figures import agrees, scan
from analyst_iv.gates import (
    ALLOW_LIST,
    ALPHA_CEILING,
    CAVEATS,
    compute_gates,
    no_verdict_gates,
)
from analyst_iv.ledger import Fact, InputRecord, Ledger, build_ledger
from analyst_iv.problems import Problem, Question, Registered
from analyst_iv.proposers import ProposerResponse
from analyst_iv.referee_bridge import (
    SRM_ALPHA,
    CountsArm,
    CountsRun,
    FindingView,
    RefereeRun,
    run_counts,
)
from analyst_iv.repair import Attempt, AttemptLog
from analyst_iv.report import (
    CAVEAT_TEXT,
    ENTRY_TEXT_CHARS,
    NO_RECOMMENDATION,
    OUTPUT_NAMES,
    PLAYER_LEVEL_CHECKS,
    REFEREE_LIMITS,
    Readout,
    escape_prose,
    missing_blockers,
    render_json,
    render_markdown,
    write_outputs,
)
from analyst_iv.staging import DataMap, TableSource
from tests.blanks import BLANK_CHARACTERS
from tests.clean_export import COVARIATE
from tests.referee_runs import clean_run, clean_spec, committed_run, offer_spec

HASH = "ab" * 32

# ----------------------------------------------------------------------------- builders


def fact(label: str, text: str, location: str, **fields: Any) -> Fact:
    values: dict[str, Any] = {"file": "brief.md", "trust": "parsed", **fields}
    return Fact(label=label, text=text, location=location, **values)


def say(sid: str, section: Any, text: str, *, cites: Sequence[str] = ("E1",), **fields: Any):
    """A sentence; `fields` set from_image, label, test, claim and action."""
    values: dict[str, Any] = {
        "from_image": False,
        "label": None,
        "test": None,
        "claim": "descriptive",
        "action": None,
        **fields,
    }
    return Sentence(id=sid, section=section, text=text, cites=tuple(cites), **values)


def attempt(task: str, text: str, number: int = 1, *, problems=(), feedback=(), **fields: Any):
    """One model call; `fields` set the subject (an image's name) and the usage."""
    response = ProposerResponse(text=text, model="replay (hand-written)", usage=fields.get("usage"))
    return Attempt(
        task=task,
        subject=fields.get("subject"),
        number=number,
        response=response,
        problems=tuple(problems),
        feedback_sent=tuple(feedback),
    )


def log(*attempts: Attempt) -> AttemptLog:
    return AttemptLog(task=attempts[0].task, subject=attempts[0].subject, attempts=attempts)


# A per-player ledger: a brief, a CSV cell and a figure read from an image.
LEDGER = build_ledger(
    [
        fact("", "The experiment ran for 21 days with random assignment.", "paragraph 1"),
        fact(
            "assigned players, control",
            "400",
            "C2 (row 2, column 'players')",
            file="assignments.csv",
            value=400.0,
        ),
        fact(
            "Conversion rate (control)",
            "4.6%",
            "top-right card",
            file="dashboard.png",
            trust="read-from-image",
            value=4.6,
            unit="percent",
        ),
    ]
)
INPUTS = (
    InputRecord(file="brief.md", sha256=HASH, bytes=1234, kind="text"),
    InputRecord(file="assignments.csv", sha256=HASH[::-1], bytes=56_789, kind="csv"),
)


def readout_of(**fields: Any) -> Readout:
    """A readout of a finished run; the fields a test names replace the defaults."""
    values: dict[str, Any] = {
        "status": "ok",
        "inputs": INPUTS,
        "ledger": LEDGER,
        "questions": (),
        "registered": (),
        "data_map": None,
        "assumptions": (),
        "run": None,
        "gates": None,
        "kept": DraftReport(sentences=()),  # an empty draft: the model said nothing
        "dropped": (),
        "logs": (),
        "replay_origin": "hand-written",
        "analyst_iv_version": "0.1.0",
        "referee_version": None,
    }
    return Readout(**{**values, **fields})


def player_readout(run: RefereeRun, sentences: Sequence[Sentence] = (), **fields: Any) -> Readout:
    """A readout of a per-player run, with the real gates unless a test hands its own."""
    values: dict[str, Any] = {
        "status": "trimmed" if fields.get("dropped") else "ok",
        "run": run,
        "gates": compute_gates(run, randomisation_stated=True),
        "kept": DraftReport(sentences=tuple(sentences)),
        "referee_version": run.referee_version,
    }
    return readout_of(**{**values, **fields})


def counts_of(control, treatment, allocation=(0.5, 0.5), names=("control", "treatment")):
    """Referee's own counts-level functions on (units, successes) of each arm."""
    arms = [
        CountsArm(name=name, units=units, successes=successes)
        for name, (units, successes) in zip(names, (control, treatment), strict=True)
    ]
    return run_counts(*arms, allocation=allocation)


def counts_ledger(counts: CountsRun) -> Ledger:
    """What the readers would make of a brief and a small CSV that hold these counts, then the
    sender's own printed rate (E6) and a figure read from a screenshot (E7)."""
    cells = [
        ("units (control)", counts.control.units, "B2"),
        ("successes (control)", counts.control.successes, "C2"),
        ("units (treatment)", counts.treatment.units, "B3"),
        ("successes (treatment)", counts.treatment.successes, "C3"),
    ]
    brief = "The control group is control. Assignment is random, 50/50. A success is a buyer."
    return build_ledger(
        [
            fact("", brief, "paragraph 1"),
            *[
                fact(label, str(n), f"{ref} (row {ref[1]}, column 'x')", file="s.csv", value=n)
                for label, n, ref in cells
            ],
            fact("rate (control)", "12.7%", "D2 (row 2, column 'rate')", file="s.csv", value=12.7),
            fact(
                "Conversion rate (treatment)",
                "13.9%",
                "top-right card",
                file="dash.png",
                trust="read-from-image",
            ),
        ]
    )


def counts_registered(counts: CountsRun) -> tuple[Registered, ...]:
    """The values the counts mapping registers: four cells (no quote), the control, the metric and,
    when a document states one, the allocation."""
    values = (counts.control.units, counts.control.successes)
    values += (counts.treatment.units, counts.treatment.successes)
    paths = ("control.units", "control.successes", "treatment.units", "treatment.successes")
    cells = [
        Registered(path=f"counts.{path}", value=str(n), kind="document", cites=(f"E{i}",), quote="")
        for i, (path, n) in enumerate(zip(paths, values, strict=True), start=2)
    ]
    said = [
        ("counts.control", "control", "The control group is control"),
        ("counts.metric", "units", "A success is a buyer"),
        ("counts.allocation", "0.5/0.5", "Assignment is random, 50/50"),
    ]
    return (
        *cells,
        *[
            Registered(path=p, value=v, kind="document", cites=("E1",), quote=q)
            for p, v, q in said
            if p != "counts.allocation" or counts.allocation is not None
        ],
    )


def counts_readout(counts: CountsRun, **fields: Any) -> Readout:
    """A readout of a per-arm summary: no run, the gates of no verdict, the real counts."""
    values: dict[str, Any] = {
        "ledger": counts_ledger(counts),
        "registered": counts_registered(counts),
        "gates": no_verdict_gates(counts),
        "referee_version": counts.referee_version,
        "counts": counts,
    }
    return readout_of(**{**values, **fields})


def answers_readout(*questions: Question, **fields: Any) -> Readout:
    """A run that stopped with questions: no run, no gates, nothing drafted."""
    values: dict[str, Any] = {"status": "needs_answers", "questions": questions, "kept": None}
    return readout_of(**{**values, **fields})


# Real runs. The 14-day run is caution with RES-007 alone (the allow-list opens it), and the 28-day
# run exported on 2026-05-12 is clear with players left out of the effect row.
def caution_run() -> RefereeRun:
    return clean_run(clean_spec(planned_duration_days=14), days=14)


def open_window_run() -> RefereeRun:
    return clean_run(
        clean_spec(planned_duration_days=28), days=28, exported_at="2026-05-12T00:00:00Z"
    )


def observed_shares_run() -> RefereeRun:
    """The committed export with its allocation set to the observed shares: only RES-002 blocks,
    and Referee still prints an effect table it calls readable."""
    spec = offer_spec()
    for arm, share in zip(spec["arms"], (0.353045, 0.370397, 0.276558), strict=True):
        arm["allocation"] = share
    return committed_run(spec)


def with_findings(run: RefereeRun, *found: tuple[str, str]) -> RefereeRun:
    """A real run with more findings of the results review (hand-made views): (rule, severity)."""
    extra = [
        FindingView(
            review="results",
            rule_id=rule,
            severity=severity,  # type: ignore[arg-type]
            title=f"A hand-made {severity} {rule}",
            why_it_matters="Because a test says so.",
            remediation="Read the evidence.",
            evidence={},
        )
        for rule, severity in found
    ]
    return dataclasses.replace(run, findings=(*run.findings, *extra))


# ----------------------------------------------------------------------------- readers


def headings(markdown: str) -> list[str]:
    """The `## ` headings in order."""
    return [line[3:] for line in markdown.split("\n") if line.startswith("## ")]


def section(markdown: str, name: str) -> list[str]:
    """The lines under the `## ` heading (sub-headings included), up to the next one."""
    lines = markdown.split("\n")
    start = lines.index(f"## {name}") + 1
    stop = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines[start:stop]


def text_of(markdown: str, name: str) -> str:
    return "\n".join(section(markdown, name))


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


def appears(forms: set[str], numbers: set[float], markdown: str, report: Any) -> list[str]:
    """Which forms occur in the Markdown or in a string of the JSON, and which numbers occur as
    a number of it."""
    found = {form for form in forms if form in markdown}
    for leaf in leaves(report):
        if isinstance(leaf, str):
            found |= {form for form in forms if form in leaf}
        elif isinstance(leaf, float):
            found |= {repr(n) for n in numbers if math.isclose(leaf, n, rel_tol=1e-9)}
    return sorted(found)


def effect_forms(numbers: set[float]) -> set[str]:
    """The ways a computed number is written again: at 4 and 6 significant digits, and as a
    percentage of two decimals (a form shorter than five characters is left out: it would match
    any other number)."""
    forms: set[str] = set()
    for number in numbers:
        forms |= {f"{abs(number):.4g}", f"{abs(number):.6g}"}
        if 1e-3 <= abs(number) <= 1:
            forms.add(f"{abs(number) * 100:.2f}")
    return {form for form in forms if len(form) >= 5}


def printed_forms(text: str) -> set[str]:
    """The ways a figure the sender printed can be written again: as written, without sign and
    percent sign, with a comma decimal, with a percent sign, as percent and as pp, divided or
    multiplied by 100, and with a thousands separator."""
    bare = text.strip().lstrip("+-").removesuffix("%").strip()
    value = Decimal(bare)
    shifted = value / 100 if text.strip().endswith("%") else value * 100
    forms = {text}
    for number in (value, shifted):
        written = format(number.normalize(), "f")
        forms |= {written, written.replace(".", ","), f"{written}%", f"{written} percent"}
        forms.add(f"{written} pp")
        whole, _, fraction = written.partition(".")
        if len(whole) > 3:
            forms.add(f"{int(whole):,}" + (f".{fraction}" if fraction else ""))
    return forms


# ----------------------------------------------------------------------------- V8


@pytest.mark.parametrize(
    "make_run",
    [
        pytest.param(committed_run, id="invalid"),
        pytest.param(caution_run, id="caution-with-an-info-finding"),
    ],
)
def test_every_finding_is_printed_whatever_the_draft_says(make_run: Callable[[], RefereeRun]):
    run = make_run()
    markdown = render_markdown(player_readout(run))  # an empty draft
    verdict = section(markdown, "Referee's verdict")

    assert f"Results review: {run.verdict}. Design review: {run.design_recommendation}." in verdict
    assert run.findings
    for found in run.findings:  # Referee's own words, severity after escalation
        line = next(line for line in verdict if line.startswith(f"- {found.rule_id} ("))
        assert found.review in line and found.severity in line and found.title in line
        assert f"  What to do: {found.remediation}" in verdict
    assert missing_blockers(markdown, run) == ()


def test_v8_names_a_blocker_whose_own_finding_is_not_printed() -> None:
    run = committed_run()
    blockers = (*run.blocking_rule_ids, *run.design_blocking_rule_ids)
    assert blockers == ("RES-001", "RES-002", "DES-001")
    # Neither a kept sentence nor the advice of another finding that names a blocker stands in
    # for the blocker's own finding.
    third = next(f for f in run.findings if f.rule_id == "DES-005")
    named = dataclasses.replace(third, remediation="See RES-001, RES-002 and DES-001.")
    run = dataclasses.replace(run, findings=tuple(named if f is third else f for f in run.findings))
    saying = (
        "RES-001, RES-002 and DES-001 are blockers, and so is - RES-001 (results review, blocker)."
    )
    naming = say("S1", "conclusions", saying)
    markdown = render_markdown(player_readout(run, [naming]))
    assert missing_blockers(markdown, run) == ()

    for rule_id in blockers:
        lines = markdown.split("\n")
        kept = [line for line in lines if not line.startswith(f"- {rule_id} (")]
        assert len(kept) == len(lines) - 1 and rule_id in "\n".join(kept)  # named elsewhere still
        assert missing_blockers("\n".join(kept), run) == (rule_id,)
        # A line of another section that is written like the finding's own (an input file can be
        # named that way) is not the finding.
        decoy = f"- {rule_id} (results review, blocker): a line of another section"
        kept.insert(kept.index("## Inputs") + 2, decoy)
        assert missing_blockers("\n".join(kept), run) == (rule_id,)
        assert missing_blockers("\n".join([*kept, decoy]), run) == (rule_id,)
    for other in (  # a longer id, a list of another kind, no finding line at all
        "- RES-0011 (results review, blocker): another rule",
        "- RES-001 (window_holds_fewer_than_3_blocks): a row of the allow-list",
        "no finding at all",
    ):
        assert missing_blockers(other, run) == blockers


# ----------------------------------------------------------------------------- no effect number


@pytest.mark.parametrize(
    "make_run",
    [
        pytest.param(observed_shares_run, id="invalid-by-RES-002-alone-and-readable"),
        pytest.param(committed_run, id="invalid-committed-export"),
    ],
)
def test_no_effect_number_when_the_verdict_is_invalid(make_run: Callable[[], RefereeRun]) -> None:
    run = make_run()
    assert run.verdict == "invalid"
    numbers = {
        value
        for row in run.effect.rows
        for value in dataclasses.astuple(row)
        if isinstance(value, float) and value != int(value)
    }
    assert len(numbers) >= 12  # a scan for a handful of numbers would pass whatever the code does
    # A model that works out the effect itself: in a sentence, in a problem line, in its raw answer.
    words = f"The difference was {run.effect.rows[0].difference}."
    # Prose where an id belongs, and an id that is no entry of the ledger: its digits could carry
    # a number as well as the prose does.
    sentence = say("S3", "conclusions", words, cites=("E1", words, "E1137"))
    problems = [
        Problem(code=c, where="S3", message=f"{words} is wrong") for c in ("V2", "V2", "V5")
    ]
    draft = attempt("draft", words + "\ud800", problems=problems)  # even a lone surrogate
    mapped = attempt(
        "map", '{"claims": []}', problems=[Problem(code="MAP", where="a", message="b")]
    )
    picture = attempt(  # what the sender's dashboard shows is a figure of the sender's own
        "image", '{"figures": [{"label": "rate", "text": "4.6%"}]}', subject="board.png"
    )
    readout = player_readout(
        run,
        [say("S1", "observations", "Control had 400 assigned players.", cites=("E2",))],
        dropped=[Dropped(sentence=sentence, problems=tuple(problems))],
        logs=(log(picture), log(mapped), log(draft)),
    )
    markdown, report = render_markdown(readout), json.loads(render_json(readout))

    assert appears(effect_forms(numbers), numbers, markdown, report) == []
    assert "No effect size is shown" in text_of(markdown, "Referee's verdict")
    assert "- S3 (conclusions): rules V2, V5" in text_of(markdown, "Not supported")
    assert "Their text is not shown" in text_of(markdown, "Not supported") and words not in markdown
    dropped = report["dropped"][0]  # the text, the test and every message are empty strings
    assert (dropped["sentence"]["text"], dropped["sentence"]["test"]) == ("", "")
    assert dropped["sentence"]["cites"] == [  # the id of an entry is kept, the rest is not
        "E1",
        "(not a ledger id)",
        "(not a ledger id)",
    ]
    assert [(p["code"], p["message"]) for p in dropped["problems"]] == [
        ("V2", ""),
        ("V2", ""),
        ("V5", ""),
    ]
    assert report["referee"]["blocking_rule_ids"] == list(run.blocking_rule_ids)
    assert report["referee"]["design_blocking_rule_ids"] == list(run.design_blocking_rule_ids)
    by_task = {entry["task"]: entry["attempts"][0] for entry in report["attempts"]}
    raw = draft.response.text
    digest = hashlib.sha256(raw.encode("utf-8", "surrogatepass")).hexdigest()
    assert by_task["draft"]["answer"] == f"withheld: sha256 {digest}, {len(raw)} characters"
    assert by_task["draft"]["problems"] == ["[V2] S3", "[V2] S3", "[V5] S3"]
    assert by_task["map"]["answer"] == '{"claims": []}'  # the map holds no computed number
    picture_text = picture.response.text
    assert by_task["image"]["answer"] == (
        f"withheld: sha256 {hashlib.sha256(picture_text.encode()).hexdigest()}, "
        f"{len(picture_text)} characters"
    )  # nor is the figure that the picture shows left in the raw answer
    assert by_task["map"]["problems"] == ["[MAP] a: b"]


def counts_leak_readout(*, flagged: bool) -> tuple[Readout, set[str], set[float]]:
    """A per-arm summary whose ledger holds the sender's own printed figures (E6 and E7), whose
    attempts carry them and whose draft has a dropped sentence in which the model worked the rates
    out. With a flagged sample ratio check the two figures are withheld in the ledger, as the
    counts readout does. Returns the readout, the forms to look for and the numbers."""
    counts = counts_of((997, 127), (781, 109) if flagged else (1000, 150))
    assert (counts.srm is not None and counts.srm.flagged) is flagged
    ledger = counts_ledger(counts)
    if flagged:
        ledger = ledger.withhold(["E6", "E7"])
    worked = "13.96% against 12.74% for control, a difference of 1.22 pp, p 0.0001"
    sentence = say(
        "S3",
        "conclusions",
        f"The treatment rate was {worked}.",
        test="Rerun it.",
        cites=("E1", worked),
    )
    problem = Problem(code="V2", where="S3", message=f"{worked} is not in a cited entry")
    image = json.dumps({"figures": [{"label": "rate", "text": "13.9%", "region": "card"}]})
    detail = "E6 ('12.7%') does not agree with 127 of 997"
    logs = (
        log(
            attempt(
                "image",
                image,
                subject="dash.png",
                problems=[Problem(code="IMAGE", where="figures[0]", message="'13.9%' is unclear")],
            )
        ),
        log(
            attempt(
                "map",
                json.dumps({"control": {"rate_cite": "E6"}, "note": "12.7%"}),
                problems=[Problem(code="COUNTS", where="control.rate_cite", message=detail)],
            ),
            attempt("map", "{}", 2, feedback=[f"[COUNTS] control.rate_cite: {detail}"]),
        ),
        log(
            attempt(
                "draft", json.dumps({"sentences": [{"text": sentence.text}]}), problems=[problem]
            ),
            attempt("draft", "{}", 2, feedback=[problem.line()]),
        ),
    )
    readout = counts_readout(
        counts,
        status="trimmed",
        ledger=ledger,
        kept=DraftReport(
            sentences=(
                say("S1", "observations", "The sample ratio check ran.", cites=("E1",)),
                say("S2", "observations", "Control had 997 units.", cites=("E2",)),
            )
        ),
        dropped=(Dropped(sentence=sentence, problems=(problem,)),),
        logs=logs,
    )
    forms = (
        printed_forms("12.7%") | printed_forms("13.9%") | {worked, "13.96%", "12.74%", "1.22 pp"}
    )
    numbers = {
        v
        for part in (counts.control_rate, counts.treatment_rate, counts.difference)
        for v in dataclasses.astuple(part)
        if isinstance(v, float) and v != int(v)
    }
    return readout, forms | effect_forms(numbers), numbers


def test_no_effect_number_when_the_sample_ratio_check_flags() -> None:
    readout, forms, numbers = counts_leak_readout(flagged=True)
    markdown, report = render_markdown(readout), json.loads(render_json(readout))

    assert len(numbers) >= 9 and {"12.7%", "13.9%"} <= forms
    assert appears(forms, numbers, markdown, report) == []
    assert "- S3 (conclusions): rules V2" in text_of(markdown, "Not supported")
    assert "Their text is not shown" in text_of(markdown, "Not supported")
    # The sender's two figures are blank in the ledger JSON; every other entry is whole.
    entries = report["ledger"]
    assert [e["withheld"] for e in entries] == [False] * 5 + [True] * 2
    for blank in entries[5:]:
        assert (blank["text"], blank["value"]) == ("", None)
        assert blank["label"] and blank["location"] and blank["trust"]
    assert report["counts"]["rates"] is None and report["counts"]["difference"] is None
    assert report["counts"]["sample_ratio"]["flagged"] is True
    # Every task's attempts: a hash and a length, and the `[CODE] where` start of each line.
    for task in report["attempts"]:
        for shown in task["attempts"]:
            assert re.fullmatch(r"withheld: sha256 [0-9a-f]{64}, \d+ characters", shown["answer"])
            for line in (*shown["problems"], *shown["feedback_sent"]):
                assert re.fullmatch(r"\[[A-Z0-9]+\] [^:]*", line)
    draft = next(task for task in report["attempts"] if task["task"] == "draft")
    assert draft["attempts"][0]["problems"] == ["[V2] S3"]
    assert draft["attempts"][1]["feedback_sent"] == ["[V2] S3"]


def test_nothing_is_withheld_when_the_check_does_not_flag() -> None:
    """The same readout with a check that passes: the scan above has something to find."""
    readout, forms, numbers = counts_leak_readout(flagged=False)
    counts = readout.counts
    assert counts is not None
    markdown, raw = render_markdown(readout), render_json(readout)
    report = json.loads(raw)

    assert appears(forms, numbers, markdown, report)
    assert f"{counts.treatment_rate.rate:.2%}" in text_of(markdown, "No Referee verdict")
    assert "13.96%" in text_of(markdown, "Not supported")
    assert "  - [V2] S3: 13.96% against 12.74%" in text_of(markdown, "Not supported")
    assert "  What would test it: Rerun it." in text_of(markdown, "Not supported")
    assert "Their text is not shown" not in text_of(markdown, "Not supported")
    assert all(entry["withheld"] is False for entry in report["ledger"])
    assert report["ledger"][5]["text"] == "12.7%"
    assert report["dropped"][0]["sentence"]["text"].startswith("The treatment rate was 13.96%")
    assert report["dropped"][0]["sentence"]["cites"][1].startswith("13.96% against")  # as written
    assert report["counts"]["rates"] and report["counts"]["difference"]
    answers = [shown["answer"] for task in report["attempts"] for shown in task["attempts"]]
    assert not any(answer.startswith("withheld") for answer in answers)
    assert "E6 ('12.7%') does not agree with 127 of 997" in raw  # a problem line, whole


# ----------------------------------------------------------------------------- printed by code


def test_the_caution_list_names_every_warning_of_the_results_review() -> None:
    caution = with_findings(
        clean_run(clean_spec(guardrail_tolerance=0.5)), ("RES-012", "warning"), ("RES-008", "info")
    )
    assert caution.verdict == "caution"
    listed = text_of(render_markdown(player_readout(caution)), "Conclusions")
    warnings = [f for f in caution.findings if f.review == "results" and f.severity == "warning"]

    assert [f.rule_id for f in warnings] == ["RES-004", "RES-012"]
    for found in warnings:
        assert found.rule_id in listed and found.title in listed
    assert "RES-008" not in listed and "DES-008" not in listed  # an info finding; a design warning
    for other in (clean_run(), committed_run()):  # clear and invalid list none under Conclusions
        assert "RES-" not in text_of(render_markdown(player_readout(other)), "Conclusions")


# What each caveat sentence must say: the facts that the owner's conditions name, as phrases.
PHRASES = {
    "criterion": [
        "Bonferroni-adjusted p value",
        "when the hypothesis registers a direction",
        "A two-sided hypothesis registers none",
        "ship stays closed",
        f"an alpha above {ALPHA_CEILING} never ships",
    ],
    "guardrail_not_verified": ["not verified", "caveat, not a clearance", "ship stays closed"],
    "short_plan": ["shorter than 21 days", "did not run", "state the days it ran"],
    "allow_list_ship": [
        "a ship recommendation would be allowed here only by",
        "Analyst's IV's own",
        "allow-list",
        "not by Referee",
        "whose verdict is caution",
        "cannot show whether an early effect fades",
        "plan the brief states is shorter than 21 days",
        "cohort check did not run",
        "export time was given",
    ],
    "units_basis": ["taken as independent", "once", "assigned players"],
    "interval_method": ["Wilson", "Wald", "pooled", "can disagree", "no adjustment"],
    "small_counts": ["rough", "10", "well under 95%", "92%"],
    "no_export_time": [
        "No export time was registered",
        "no outcome window was checked",
        "does not rest on a check",
    ],
}


def test_every_caveat_code_has_a_sentence_with_its_facts() -> None:
    assert set(CAVEAT_TEXT) == set(CAVEATS) and len(CAVEATS) == 10
    for code, phrases in PHRASES.items():
        for phrase in phrases:
            assert phrase in CAVEAT_TEXT[code], (code, phrase)
    assert "registered direction" not in CAVEAT_TEXT["criterion"]  # a two-sided one has none
    assert all(text.strip() and "\n" not in text for text in CAVEAT_TEXT.values())


@pytest.mark.parametrize(
    "make_run",
    [
        pytest.param(clean_run, id="a-plan-of-21-days"),
        pytest.param(caution_run, id="a-plan-of-14-days-that-ships-through-the-allow-list"),
        pytest.param(open_window_run, id="a-plan-of-28-days"),
        pytest.param(committed_run, id="an-invalid-verdict"),
    ],
)
def test_every_run_with_a_verdict_says_what_a_verdict_is_not_and_that_no_trend_over_time_is_checked(
    make_run: Callable[[], RefereeRun],
) -> None:
    limits = text_of(render_markdown(player_readout(make_run())), "What this does not tell you")

    assert len(REFEREE_LIMITS) == 2
    for sentence, phrases in zip(
        REFEREE_LIMITS,
        (
            (
                "no rule that ran found a blocker or a warning",
                "does not say that the effect is real",
            ),
            ("no time-trend check at any plan length", "not a test for novelty or fading"),
        ),
        strict=True,
    ):
        assert f"- {sentence}" in limits
        assert all(phrase in sentence for phrase in phrases)
    counts = counts_readout(counts_of((24310, 1021), (24150, 1111)))  # no verdict, so none
    assert not any(s in render_markdown(counts) for s in REFEREE_LIMITS)


def test_the_allow_list_sentence_is_printed_under_recommendations_and_not_under_limits() -> None:
    run = with_findings(clean_run(), ("RES-007", "info"))  # the rule's finding, but no warning
    gates = compute_gates(run, randomisation_stated=True)
    gates = dataclasses.replace(gates, caveats=("allow_list_ship", "no_export_time"))
    markdown = render_markdown(player_readout(run, gates=gates))

    sentence = CAVEAT_TEXT["allow_list_ship"]
    assert sentence in text_of(markdown, "Recommendations")
    assert sentence not in text_of(markdown, "What this does not tell you")
    assert CAVEAT_TEXT["no_export_time"] in text_of(markdown, "What this does not tell you")
    assert ALLOW_LIST[0].why not in markdown  # no warning of the rule for a row to cover


def test_registered_values_the_data_map_and_the_assumptions_are_printed_with_their_source() -> None:
    registered = (
        Registered(
            path="arms[0].allocation",
            value="1/3",
            kind="document",
            cites=("E1", "E2", "E99", "E1", "E2", "E99"),  # a repeated cite is printed once
            quote="random assignment",
        ),
        Registered(
            path="counts.control.units", value="400", kind="document", cites=("E2",), quote=""
        ),
        Registered(path="title", value="Offer page", kind="inferred", cites=(), quote=""),
        Registered(
            path="design.alpha", value="0.05", kind="document", cites=("E3",), quote="alpha"
        ),
    )
    data_map = DataMap(
        experiment_id="offer_2026",
        assignments=TableSource(
            file="assignments.csv", columns={"arm": "group", "assigned_at_utc": "joined"}
        ),
        exposures=TableSource(file="exposures.csv", columns={"exposed_at_utc": "seen"}),
        outcomes=TableSource(file="outcomes.csv", columns={"purchased_7d": "bought"}),
    )
    assumptions = ("experiment_id taken from the spec id",)
    markdown = render_markdown(
        player_readout(
            clean_run(), registered=registered, data_map=data_map, assumptions=assumptions
        )
    )
    mapping = text_of(markdown, "Mapping")

    assert "`arms[0].allocation` = 1/3 (document)." in mapping and '"random assignment"' in mapping
    assert "E1 (brief.md, paragraph 1)" in mapping  # every cite, with its file and location
    assert "E99 (not in the ledger)" in mapping and mapping.count("E99") == 1
    assert mapping.count("E1 (brief.md, paragraph 1)") == 1
    assert (
        "E2 (assignments.csv, C2 (row 2, column 'players'); label: assigned players, control)"
        in mapping
    )
    assert (
        "`title` = Offer page (inferred by the model, not from a document: confirm it)." in mapping
    )
    assert (
        "assignments (file assignments.csv): arm from group, assigned_at_utc from joined" in mapping
    )
    assert (
        "outcomes (file outcomes.csv): purchased_7d from bought" in mapping
        and "offer_2026" in mapping
    )
    assert "experiment_id taken from the spec id" in mapping
    # The place and the label of a figure read from a picture are what the model wrote: only the
    # file of the picture is printed, as in a question.
    assert "`design.alpha` = 0.05 (document). Source: E3 (dashboard.png). " in mapping
    assert "top-right card" not in mapping and "Conversion rate" not in mapping


def test_the_effect_row_says_who_it_reads_and_who_was_left_out() -> None:
    run = open_window_run()
    assert dict(run.effect.left_out) == {"control": 36, "variant_b": 42}
    verdict = text_of(render_markdown(player_readout(run)), "Referee's verdict")

    assert f"Effect row: read among {run.effect.population}." in verdict
    assert "Left out, because their outcome window had not closed at the export time" in verdict
    assert "(2026-05-12T00:00:00Z): control 36, variant_b 42." in verdict
    assert "Ship waits for an export taken after the last window closes." in verdict
    one = {"control": 0, "variant_b": 1}  # one player is said; every arm is named, in spec order
    edited = dataclasses.replace(run, effect=dataclasses.replace(run.effect, left_out=one))
    assert "control 0, variant_b 1." in text_of(
        render_markdown(player_readout(edited)), "Referee's verdict"
    )

    invalid = observed_shares_run()  # players left out of an invalid run: nothing is said
    open_invalid = dataclasses.replace(
        invalid, effect=dataclasses.replace(invalid.effect, left_out={"control": 3})
    )
    for quiet in (clean_run(), open_invalid):  # nobody left out; or the effect is withheld
        text = text_of(render_markdown(player_readout(quiet)), "Referee's verdict")
        assert "Effect row:" not in text and "Left out" not in text and "Ship waits" not in text


def start_date_spec() -> dict[str, Any]:
    spec = clean_spec(14)
    spec["design"]["start_utc"] = "2026-04-12T00:00:00Z"  # a day after the first assignment
    return spec


def with_a_covariate(spec: dict[str, Any]) -> dict[str, Any]:
    spec["design"]["pre_period_covariate"] = COVARIATE
    return spec


def with_alpha_of_a_tenth(spec: dict[str, Any]) -> dict[str, Any]:
    spec["design"]["alpha"] = 0.1
    return spec


def with_a_sequential_rule(spec: dict[str, Any]) -> dict[str, Any]:
    spec["procedure"]["stopping_rule"] = "sequential"
    return spec


def with_population(run: RefereeRun, **changes: Any) -> RefereeRun:
    return dataclasses.replace(run, population=dataclasses.replace(run.population, **changes))


SHORT_OF_THE_PLAN = "Ship waits for a test that ran to its planned length."
THE_SENDERS_FIGURES = (
    "Figures in the sentences below that Referee did not compute are the sender's own, from a "
    "document or a picture; Referee did not check them."
)
VERDICT_NOTES = [
    pytest.param(
        lambda: clean_run(start_date_spec()),
        ["37 players assigned before the start date are in no count."],
        ["NOT TO BE READ", "ran short"],
        id="a-start-date-leaves-players-out",
    ),
    pytest.param(
        lambda: with_population(clean_run(), ignored_before_start=1),
        ["1 player assigned before the start date is in no count."],
        ["1 players"],
        id="one-player",
    ),
    pytest.param(
        lambda: clean_run(with_a_covariate(clean_spec()), covariate_shift=1.5),
        [
            "NOT TO BE READ (Referee): the covariate's mean differs between control and "
            "variant_b by more than chance allows, so it may have been affected by the "
            "treatment. Do not read the adjusted estimate."
        ],
        ["players assigned before", "ran short"],
        id="a-covariate-that-differs-between-the-arms",
    ),
    pytest.param(
        lambda: clean_run(with_a_covariate(clean_spec()), covariate_shift=0.0),
        [],
        ["NOT TO BE READ"],
        id="a-balanced-covariate",
    ),
    pytest.param(
        lambda: clean_run(clean_spec(28), exported_at="2026-05-12T00:00:00Z"),
        [
            "The test ran short of its plan: the assignments span 21 of the 28 planned days, and "
            "the export was taken before the planned end of the experiment "
            f"(2026-05-16T00:46:48Z). {SHORT_OF_THE_PLAN}"
        ],
        ["NOT TO BE READ", "players assigned before"],
        id="export-taken-early-and-fewer-days-than-planned",
    ),
    pytest.param(
        lambda: clean_run(clean_spec(28), exported_at=None),
        ["the assignments span 21 of the 28 planned days. " + SHORT_OF_THE_PLAN],
        ["the export was taken before the planned end"],
        id="fewer-days-than-planned-and-no-export-time",
    ),
    pytest.param(
        lambda: with_population(
            clean_run(), as_of_interim=True, as_of_planned_end="2026-05-09T00:46:48Z"
        ),
        [
            "The test ran short of its plan: the export was taken before the planned end of the "
            f"experiment (2026-05-09T00:46:48Z). {SHORT_OF_THE_PLAN}"
        ],
        ["planned days"],
        id="export-taken-before-the-planned-end-only",
    ),
    pytest.param(
        lambda: clean_run(with_a_sequential_rule(clean_spec())),
        [
            "The spec registers a sequential stopping rule, which Referee cannot check: the p "
            "value of its effect table is for one look at the planned end. Ship waits for a test "
            "that was analysed once, at its planned end."
        ],
        ["players assigned before", "NOT TO BE READ", "ran short"],
        id="a-sequential-stopping-rule",
    ),
    pytest.param(
        lambda: clean_run(with_a_sequential_rule(clean_spec(guardrail_tolerance=0.3))),
        ["The spec registers a sequential stopping rule, which Referee cannot check"],
        ["players assigned before", "NOT TO BE READ", "ran short"],
        id="a-sequential-stopping-rule-under-an-invalid-verdict",
    ),
    pytest.param(
        committed_run,
        ["No effect size is shown", THE_SENDERS_FIGURES],
        [],
        id="an-invalid-verdict-says-whose-figures-are-not-referees",
    ),
    pytest.param(
        lambda: clean_run(),
        [],
        [
            "players assigned before",
            "NOT TO BE READ",
            "ran short",
            SHORT_OF_THE_PLAN,
            "stopping rule",
            THE_SENDERS_FIGURES,
        ],
        id="nothing-to-say",
    ),
]


@pytest.mark.parametrize(("make_run", "present", "absent"), VERDICT_NOTES)
def test_the_verdict_section_says_what_the_gates_read_beside_the_findings(
    make_run: Callable[[], RefereeRun], present: list[str], absent: list[str]
) -> None:
    verdict = text_of(render_markdown(player_readout(make_run())), "Referee's verdict")

    for fragment in present:
        assert fragment in verdict
    for fragment in absent:
        assert fragment not in verdict


def with_a_decrease_registered(spec: dict[str, Any]) -> dict[str, Any]:
    spec["hypothesis"]["direction"] = "decrease"  # the clean export shows a rise
    return spec


def with_a_two_sided_hypothesis(spec: dict[str, Any]) -> dict[str, Any]:
    spec["hypothesis"]["direction"] = "two_sided"
    return spec


def with_a_continuous_metric(run: RefereeRun) -> RefereeRun:
    return dataclasses.replace(run, effect=dataclasses.replace(run.effect, kind="continuous"))


def with_a_second_arm(run: RefereeRun) -> RefereeRun:
    """The effect table of two arms against control (the second one a hand-made row), so that
    each p value is corrected for two comparisons."""
    row = run.effect.rows[0]
    other = dataclasses.replace(row, arm="variant_c", difference=0.02, adjusted_p_value=0.6)
    effect = dataclasses.replace(run.effect, rows=(row, other), comparisons=2)
    return dataclasses.replace(run, effect=effect)


def with_figures(run: RefereeRun, **changes: Any) -> RefereeRun:
    """The run whose effect table has these figures in its one row."""
    (row,) = run.effect.rows
    rows = (dataclasses.replace(row, **changes),)
    return dataclasses.replace(run, effect=dataclasses.replace(run.effect, rows=rows))


def with_no_adjustment(run: RefereeRun) -> RefereeRun:
    """The spec registers no correction for its comparisons: Referee's adjusted p is the plain p."""
    return dataclasses.replace(run, effect=dataclasses.replace(run.effect, adjustment="none"))


def primary(arm: str = "variant_b") -> str:
    return f"Primary metric purchased_7d, {arm} against control (Analyst's IV's own criterion):"


CORRECTED = "Adjusted p value, corrected for 1 comparison (bonferroni): 0.0004409."
OPEN_SHIP = (
    "Ship: open. Nothing the gates read closes a ship recommendation; that is not a "
    "recommendation to ship."
)
ALLOW_LIST_SHIP = (
    "Ship: open, by Analyst's IV's own allow-list and not by Referee, whose verdict is caution. "
    "Nothing the gates read closes a ship recommendation; that is not a recommendation to ship."
)
RISE = "the adjusted p value is below the registered alpha and the difference is in the registered "
PRIMARY_METRIC = [
    pytest.param(
        clean_run,
        [
            primary(),
            "- Row used: unadjusted. Difference, treatment minus control: +11.00 pp, 95% interval "
            "+4.91 pp to +17.09 pp.",
            f"- {CORRECTED} Registered alpha: 0.05; registered direction: increase.",
            f"- Result: significant. variant_b (unadjusted row): {RISE}direction (increase).",
            OPEN_SHIP,
        ],
        [],
        id="a-significant-rise",
    ),
    pytest.param(
        caution_run,
        [ALLOW_LIST_SHIP],
        [OPEN_SHIP],
        id="a-ship-that-rests-on-the-allow-list-says-so-in-the-line-itself",
    ),
    pytest.param(
        lambda: clean_run(with_a_covariate(clean_spec()), covariate_shift=0.0),
        [
            "- Row used: CUPED-adjusted. Difference, treatment minus control: +11.12 pp, 95% "
            "interval +5.02 pp to +17.22 pp.",
            "- Adjusted p value, corrected for 1 comparison (bonferroni): 0.000364. Registered "
            "alpha: 0.05; registered direction: increase.",
            f"- Result: significant. variant_b (adjusted row): {RISE}direction (increase).",
        ],
        [],
        id="the-adjusted-row-when-a-covariate-was-applied",
    ),
    pytest.param(
        lambda: with_a_continuous_metric(clean_run()),
        [
            "- Row used: unadjusted. Difference, treatment minus control: +0.11, 95% interval "
            "+0.049128 to +0.170872.",
        ],
        [],
        id="a-continuous-metric-is-not-in-pp",
    ),
    pytest.param(
        lambda: clean_run(with_a_decrease_registered(clean_spec())),
        [
            f"- {CORRECTED} Registered alpha: 0.05; registered direction: decrease.",
            "- Result: not significant. variant_b (unadjusted row): the difference is not in the "
            "registered direction (decrease).",
            "Ship: closed because not every comparison of the primary metric is significant by "
            "Analyst's IV's own criterion (not_significant).",
        ],
        [],
        id="a-rise-against-a-registered-decrease",
    ),
    pytest.param(
        lambda: clean_run(with_a_two_sided_hypothesis(clean_spec())),
        [
            f"- {CORRECTED} Registered alpha: 0.05; registered direction: none (the hypothesis is "
            "two-sided).",
            "- Result: significant. variant_b (unadjusted row): the adjusted p value is below the "
            "registered alpha; the hypothesis is two-sided, so it registers no direction.",
            "Ship: closed because the registered hypothesis is two-sided, so it names no "
            "direction and a fall cannot be told from a win: register increase or decrease to "
            "allow a ship (direction_unregistered).",
        ],
        [],
        id="a-two-sided-hypothesis-can-be-significant-and-never-ships",
    ),
    pytest.param(
        lambda: with_a_second_arm(clean_run()),
        [
            primary("variant_b"),
            "- Adjusted p value, corrected for 2 comparisons (bonferroni): 0.0004409. Registered "
            "alpha: 0.05; registered direction: increase.",
            primary("variant_c"),
            "- Row used: unadjusted. Difference, treatment minus control: +2.00 pp, 95% interval "
            "+4.91 pp to +17.09 pp.",
            "- Adjusted p value, corrected for 2 comparisons (bonferroni): 0.6. Registered "
            "alpha: 0.05; registered direction: increase.",
            "- Result: not significant. variant_c (unadjusted row): the adjusted p value is not "
            "below the registered alpha.",
        ],
        [],
        id="a-block-for-each-arm",
    ),
    pytest.param(
        lambda: clean_run(with_a_sequential_rule(clean_spec())),
        [
            "Ship: closed because the spec registers a sequential stopping rule, which Referee "
            "cannot check: its p value is for one look at the planned end; a ship needs a test "
            "that was analysed once, at its planned end (sequential_not_checked).",
        ],
        [],
        id="a-code-that-closes-ship-is-given-with-its-reason",
    ),
    pytest.param(
        lambda: with_a_second_arm(with_no_adjustment(clean_run())),
        [
            primary("variant_b"),
            "- P value: 0.0004409 (the spec registers no correction for its 2 comparisons). "
            "Registered alpha: 0.05; registered direction: increase.",
            "- P value: 0.6 (the spec registers no correction for its 2 comparisons). "
            "Registered alpha: 0.05; registered direction: increase.",
        ],
        ["Adjusted p value", "(none)"],
        id="a-spec-that-registers-no-correction-does-not-print-one",
    ),
    *[
        pytest.param(
            lambda p=p: with_figures(clean_run(), adjusted_p_value=p),
            [
                f"- Adjusted p value, corrected for 1 comparison (bonferroni): {shown}. "
                "Registered alpha: 0.05; registered direction: increase.",
                f"- Result: {result}. variant_b (unadjusted row): {why}",
            ],
            [],
            id=f"a-p-value-of-{shown.replace(' ', '-')}-against-an-alpha-of-0.05-is-"
            f"{result.replace(' ', '-')}",
        )
        for p, shown, result, why in [
            (0.04996, "0.04996", "significant", f"{RISE}direction (increase)."),
            (
                0.05004,
                "0.05004",
                "not significant",
                "the adjusted p value is not below the registered alpha.",
            ),
            (0.049999999, "0.049999999", "significant", f"{RISE}direction (increase)."),
            (0.0499951, "0.049995", "significant", f"{RISE}direction (increase)."),
            (
                0.05,
                "0.05",
                "not significant",
                "the adjusted p value is not below the registered alpha.",
            ),
            # Referee's p value is exactly 0.0 when it underflowed, and the entry for it in the
            # ledger says "below about 1e-300": a p value of 0 is no p value.
            (0.0, "below 1e-300", "significant", f"{RISE}direction (increase)."),
        ]
    ],
    *[
        pytest.param(
            lambda figures=figures: with_a_continuous_metric(with_figures(clean_run(), **figures)),
            [f"- Row used: unadjusted. Difference, treatment minus control: {shown}."],
            [],
            id=f"an-amount-of-{figures['difference']}-has-no-exponent",
        )
        for figures, shown in [
            (
                {"difference": 1234567.891, "ci_low": 1234000.25, "ci_high": 1235000.75},
                "+1,234,568, 95% interval +1,234,000 to +1,235,001",
            ),
            (
                {"difference": 123456.789, "ci_low": 100000.5, "ci_high": 150000.25},
                "+123,457, 95% interval +100,000 to +150,000",
            ),
            (
                {"difference": 0.0000123457, "ci_low": -0.00000123457, "ci_high": 0.0000246914},
                "+0.0000123457, 95% interval -0.00000123457 to +0.0000246914",
            ),
            # Referee rounds to six decimals: a tie of the means is exactly 0.0, which has no log
            ({"difference": 0.0, "ci_low": -0.5, "ci_high": 0.5}, "+0, 95% interval -0.5 to +0.5"),
        ]
    ],
    pytest.param(
        lambda: clean_run(with_a_covariate(clean_spec()), covariate_shift=1.5),
        [
            primary(),
            "- Result: not significant. variant_b (adjusted row): Referee says not to read the "
            "adjusted estimate, because the covariate differs between the arms.",
        ],
        ["Row used", "Difference, treatment minus control", "Adjusted p value"],  # not to be read
        id="an-adjusted-estimate-that-referee-says-not-to-read-has-no-figures",
    ),
]


@pytest.mark.parametrize(("make_run", "lines", "absent"), PRIMARY_METRIC)
def test_the_verdict_section_prints_the_primary_metric_and_whether_ship_is_open(
    make_run: Callable[[], RefereeRun], lines: list[str], absent: list[str]
) -> None:
    verdict = section(render_markdown(player_readout(make_run())), "Referee's verdict")

    for line in lines:
        assert line in verdict, line
    for fragment in absent:
        assert not [line for line in verdict if fragment in line], fragment


# What the Ship line of an invalid run says: the reasons that do not read the effect table, in the
# order of the codes, and that the others are left out.
INVALID_SHIP = (
    "Ship: closed because Referee's verdict is invalid (verdict_invalid); Referee's design review "
    "recommends revise (design_revise); the test has more than two arms (several_arms). "
    "Reasons that read the effect table are left out, because that table is not shown."
)


def ship_line(run: RefereeRun) -> str:
    verdict = section(render_markdown(player_readout(run)), "Referee's verdict")
    (line,) = [line for line in verdict if line.startswith("Ship:")]
    return line


def test_an_invalid_verdict_prints_no_primary_metric_and_says_why_ship_is_closed() -> None:
    run = observed_shares_run()  # invalid by RES-002 alone, and Referee calls its table readable
    readout = player_readout(run)
    verdict = section(render_markdown(readout), "Referee's verdict")

    assert not [line for line in verdict if line.startswith("Primary metric")]
    assert not [line for line in verdict if "Registered alpha" in line]
    blockers = readout.gates.ship_blockers if readout.gates else ()
    assert blockers[:3] == (
        "verdict_invalid",
        "design_revise",
        "not_significant",
    )  # all in the JSON
    assert INVALID_SHIP in verdict


def with_a_table_of_a_large_effect(run: RefereeRun) -> RefereeRun:
    """Every comparison significant, +25 pp: what the withheld table could say instead."""
    rows = [
        dataclasses.replace(
            row, difference=0.25, ci_low=0.2, ci_high=0.3, p_value=1e-9, adjusted_p_value=1e-9
        )
        for row in run.effect.rows
    ]
    return dataclasses.replace(run, effect=dataclasses.replace(run.effect, rows=tuple(rows)))


def with_players_left_out_of_the_table(run: RefereeRun) -> RefereeRun:
    left_out = dict.fromkeys(run.effect.left_out, 3)
    return dataclasses.replace(run, effect=dataclasses.replace(run.effect, left_out=left_out))


def with_a_covariate_that_differs(run: RefereeRun) -> RefereeRun:
    flagged = ("variant_b",)
    effect = dataclasses.replace(run.effect, covariate_balance_flagged_arms=flagged)
    return dataclasses.replace(run, effect=effect)


@pytest.mark.parametrize(
    "table",
    [
        with_a_table_of_a_large_effect,
        with_players_left_out_of_the_table,
        with_a_covariate_that_differs,
    ],
)
def test_the_ship_line_of_an_invalid_verdict_is_the_same_whatever_the_withheld_table_says(
    table: Callable[[RefereeRun], RefereeRun],
) -> None:
    run = observed_shares_run()  # its effect table is not significant, nobody is left out

    assert ship_line(table(run)) == ship_line(run) == INVALID_SHIP


def recommendations_of(run: RefereeRun, *actions: str) -> list[str]:
    """The lines under Recommendations when the model's sentences have these actions."""
    kept = [
        say(f"S{i}", "recommendations", f"Sentence {i}.", action=a)
        for i, a in enumerate(actions, 1)
    ]
    return section(render_markdown(player_readout(run, kept)), "Recommendations")


ALPHA_005 = (
    "Registered alpha: 0.05. A ship recommendation needs the adjusted p value of the primary arm "
    "below it."
)
ALPHA_01 = ALPHA_005.replace("0.05", "0.1")
# The same line for a spec that registers no correction: the p value is the plain one.
ALPHA_005_PLAIN = ALPHA_005.replace("the adjusted p value", "the p value")
NO_TIME = CAVEAT_TEXT["no_export_time"]


@pytest.mark.parametrize(
    ("make_run", "actions", "present", "absent"),
    [
        pytest.param(clean_run, ("ship",), [ALPHA_005], [NO_TIME, ALPHA_005_PLAIN], id="ship"),
        pytest.param(
            lambda: with_no_adjustment(clean_run()),
            ("ship",),
            [ALPHA_005_PLAIN],
            [ALPHA_005],
            id="no-correction-is-registered",
        ),
        pytest.param(
            lambda: clean_run(with_alpha_of_a_tenth(clean_spec())),
            ("ship",),
            [ALPHA_01],
            [ALPHA_005],
            id="the-alpha-is-the-registered-one",
        ),
        pytest.param(
            lambda: clean_run(exported_at=None),
            ("ship",),
            [ALPHA_005, NO_TIME],
            [],
            id="ship-and-no-export-time-was-registered",
        ),
        pytest.param(
            lambda: clean_run(exported_at=None),
            ("hold", "rerun"),
            [],
            ["Registered alpha", NO_TIME],
            id="no-ship-sentence-and-no-time",
        ),
        pytest.param(clean_run, ("hold",), [], ["Registered alpha"], id="no-ship-sentence"),
    ],
)
def test_a_kept_ship_sentence_is_followed_by_the_alpha_and_by_what_no_export_time_leaves_unchecked(
    make_run: Callable[[], RefereeRun],
    actions: tuple[str, ...],
    present: list[str],
    absent: list[str],
) -> None:
    text = "\n".join(recommendations_of(make_run(), *actions))

    for fragment in present:
        assert fragment in text
    for fragment in absent:
        assert fragment not in text


# While ship is open the notes that follow a ship (the registered alpha, and the values it rests on
# with their quotes) are printed when a kept sentence recommends it or says it, whatever the label
# of its action: V7 reads no wording of ship while ship is open, so the label alone must not decide.
SAYS = [  # the section, the action, whether the verifier found ship wording, whether notes follow
    ("recommendations", "ship", False, True, "the-action-alone"),
    ("recommendations", "hold", True, True, "ship-wording-in-a-hold"),
    ("conclusions", None, True, True, "ship-wording-in-a-conclusion"),
    ("observations", None, True, True, "ship-wording-in-an-observation"),
    ("recommendations", "hold", False, False, "a-hold"),
    ("observations", None, False, False, "none"),
]


@pytest.mark.parametrize(
    ("section_name", "action", "said", "notes"),
    [pytest.param(*row[:4], id=row[4]) for row in SAYS],
)
def test_the_notes_of_a_ship_follow_the_ship_that_a_sentence_says_and_not_the_label_of_its_action(
    section_name: str, action: str | None, said: bool, notes: bool
) -> None:
    run = clean_run()
    assert compute_gates(run, randomisation_stated=True).ship_allowed
    kept = [say("S1", section_name, "Sentence 1.", action=action)]
    registered = (stated("design.alpha", "0.05", "alpha 0.05"),)
    ship_said = frozenset({"S1"} if said else ())

    readout = player_readout(run, kept, registered=registered, ship_said=ship_said)
    lines = section(render_markdown(readout), "Recommendations")

    assert (ALPHA_005 in lines) is notes
    assert any("which a model read from the documents" in line for line in lines) is notes
    assert any("`design.alpha` = 0.05" in line for line in lines) is notes


def stated(path: str, value: str, quote: str) -> Registered:
    return Registered(path=path, value=value, kind="document", cites=("E1",), quote=quote)


# What a model read from the brief. A ship rests on the direction, the arms (their names, shares
# and which one is the control), alpha, the planned duration, the stopping rule, the statement that
# assignment was random and the time the export was taken (it decides which players are left out
# for an open outcome window, and whether the test ran to its plan); the power and the title are
# no part of it.
RESTS_ON = (
    stated("hypothesis.direction", "increase", "Direction: increase."),
    stated("design.power", "0.8", "power 80%"),
    stated("arms[0].name", "control", "control (the control) and variant_b"),
    stated("arms[0].allocation", "0.5", "Two arms get 50% of the players each"),
    stated("arms[0].is_control", "true", "control (the control)"),
    stated("arms[1].name", "variant_b", "control (the control) and variant_b"),
    stated("arms[1].allocation", "0.5", "Two arms get 50% of the players each"),
    stated("arms[1].is_control", "false", "control (the control) and variant_b"),
    stated("design.alpha", "0.05", "alpha 0.05"),
    stated("design.alpha_adjustment", "none", "no alpha adjustment"),
    stated("design.planned_duration_days", "21", "planned duration 21 days"),
    stated("procedure.stopping_rule", "fixed_horizon", "fixed_horizon stopping rule"),
    stated("stated.randomised", "true", "Players were randomly assigned to the arms"),
    stated(
        "data.exported_at_utc",
        "2026-05-20T00:00:00Z",
        "The export was taken at 2026-05-20T00:00:00Z",
    ),
    stated("title", "Offer page", "titled Offer page"),
)
SHIP_RESTS_ON = [
    "- `hypothesis.direction` = increase (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "Direction: increase.".',
    "- `arms[0].name` = control (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "control (the control) and variant_b".',
    "- `arms[0].allocation` = 0.5 (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "Two arms get 50% of the players each".',
    "- `arms[0].is_control` = true (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "control (the control)".',
    "- `arms[1].name` = variant_b (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "control (the control) and variant_b".',
    "- `arms[1].allocation` = 0.5 (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "Two arms get 50% of the players each".',
    "- `arms[1].is_control` = false (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "control (the control) and variant_b".',
    '- `design.alpha` = 0.05 (document). Source: E1 (brief.md, paragraph 1). Quote: "alpha 0.05".',
    "- `design.planned_duration_days` = 21 (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "planned duration 21 days".',
    "- `procedure.stopping_rule` = fixed_horizon (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "fixed_horizon stopping rule".',
    "- `stated.randomised` = true (document). Source: E1 (brief.md, paragraph 1)."
    ' Quote: "Players were randomly assigned to the arms".',
    "- `data.exported_at_utc` = 2026-05-20T00:00:00Z (document). Source: E1 (brief.md,"
    ' paragraph 1). Quote: "The export was taken at 2026-05-20T00:00:00Z".',
]


@pytest.mark.parametrize(
    ("actions", "registered", "shown"),
    [
        pytest.param(("ship",), RESTS_ON, True, id="a-ship-sentence"),
        pytest.param(("hold", "rerun"), RESTS_ON, False, id="no-ship-sentence"),
        pytest.param(("ship",), (), False, id="a-ship-sentence-and-nothing-registered"),
    ],
)
def test_a_kept_ship_sentence_is_followed_by_the_values_it_rests_on_with_their_quotes(
    actions: tuple[str, ...], registered: tuple[Registered, ...], shown: bool
) -> None:
    kept = [
        say(f"S{i}", "recommendations", f"Sentence {i}.", action=a)
        for i, a in enumerate(actions, 1)
    ]
    lines = section(
        render_markdown(player_readout(clean_run(), kept, registered=registered)), "Recommendations"
    )

    assert [line for line in SHIP_RESTS_ON if line in lines] == (SHIP_RESTS_ON if shown else [])
    text = "\n".join(lines)
    assert ("which a model read from the documents" in text) is shown
    for other in ("design.power", "design.alpha_adjustment", "`title`"):
        assert other not in text  # no part of what a ship rests on
    if shown:  # after the alpha that the spec holds, in the order that the Mapping section has them
        assert text.index(ALPHA_005) < text.index("hypothesis.direction")
        places = [lines.index(line) for line in SHIP_RESTS_ON]
        assert places == sorted(places)


NOTE = "a ship recommendation would be allowed here only by"
WEEKDAYS = "- DES-002: the plan is not a whole number of weeks, so some weekdays weigh more."


def with_a_design_warning(run: RefereeRun, rule: str) -> RefereeRun:
    """A real run with one more finding of the design review (a hand-made view): its rule id."""
    found = FindingView(
        review="design",
        rule_id=rule,
        severity="warning",
        title=f"A hand-made {rule}",
        why_it_matters="Because a test says so.",
        remediation="Do what the test says.",
        evidence={},
    )
    return dataclasses.replace(run, findings=(found, *run.findings))


@pytest.mark.parametrize(
    ("make_run", "sentences", "note"),
    [
        pytest.param(caution_run, [("recommendations", "ship")], True, id="a-ship-sentence"),
        pytest.param(caution_run, [("observations", None)], True, id="no-recommendation"),
        pytest.param(
            lambda: with_a_design_warning(caution_run(), "DES-002"),
            [("recommendations", "ship")],
            True,
            id="a-plan-that-is-not-whole-weeks",
        ),
        pytest.param(clean_run, [("recommendations", "ship")], False, id="clear"),
        pytest.param(
            lambda: with_findings(caution_run(), ("RES-012", "warning")),
            [("recommendations", "hold")],
            False,
            id="a-warning-off-the-list",
        ),
    ],
)
def test_the_allow_list_note_follows_the_recommendation_and_only_when_ship_rests_on_it(
    make_run: Callable[[], RefereeRun], sentences: list[tuple[str, str | None]], note: bool
) -> None:
    run = make_run()
    kept = [
        say(f"S{i}", name, f"Sentence {i}.", action=action)
        for i, (name, action) in enumerate(sentences, start=1)
    ]
    markdown = render_markdown(player_readout(run, kept))
    lines = section(markdown, "Recommendations")
    short_plan = run.spec.planned_duration_days < 21  # printed, unless the note says it

    assert markdown.count(NOTE) == (1 if note else 0)
    assert (CAVEAT_TEXT["short_plan"] in markdown) == (short_plan and not note)
    if not note:
        return
    text = "\n".join(lines)
    said = [i for i, line in enumerate(lines) if "Sentence" in line or NO_RECOMMENDATION in line]
    assert said and max(said) < next(i for i, line in enumerate(lines) if NOTE in line)
    assert (NO_RECOMMENDATION in text) == (sentences[0][0] == "observations")  # then the note
    allowed = ALLOW_LIST[0]  # the allow-listed warning, its reason and why
    assert f"- {allowed.rule_id} ({allowed.reason}): {allowed.why}" in lines
    assert (WEEKDAYS in lines) is any(found.rule_id == "DES-002" for found in run.findings)
    assert NOTE not in text_of(markdown, "What this does not tell you")


# ----------------------------------------------------------------------------- the counts report


def test_a_counts_report_has_its_own_verdict_section_and_never_says_ship() -> None:
    counts = counts_of((24310, 1021), (24150, 1111))
    keyed = (
        Registered(  # a table of several metrics: the key, its two cells and the brief's sentence
            path="counts.key",
            value="signup",
            kind="document",
            cites=("E3", "E5", "E1"),
            quote="A success",
        )
    )
    markdown = render_markdown(
        counts_readout(counts, registered=(*counts_registered(counts), keyed))
    )
    lines = markdown.split("\n")
    verdict = text_of(markdown, "No Referee verdict")
    mapping = text_of(markdown, "Mapping")

    assert lines[0] == "# Analyst's IV readout" and lines[2].startswith("OK")
    assert lines[3] == "Counts-level readout: no Referee verdict."
    assert "Referee's verdict" not in headings(markdown)
    assert "no per-player data" in verdict and "no Referee review ran" in verdict
    # The sample ratio check, then the table: Referee's own numbers for these counts.
    assert "split a document states, 0.5 to 0.5)" in verdict and "Not flagged" in verdict
    assert (
        "observed control 24,310, treatment 24,150; expected control 24,230.0, treatment 24,230.0; "
        "chi-square 0.5283"
    ) in verdict
    assert (
        "1 degree(s) of freedom, p 0.4673" in verdict and "The first row is the control" in verdict
    )
    # A Markdown table needs a blank line before it, and the sentence after it one before the next.
    assert ". Not flagged.\n\n| Arm | Units | Successes | Rate | 95% Wilson interval |" in verdict
    assert "second the treatment arm.\n\nDifference, treatment minus control" in verdict
    assert (  # the header, its separator and the first row are one table; a blank line ends it
        "| Arm | Units | Successes | Rate | 95% Wilson interval |\n"
        "| --- | ---: | ---: | ---: | --- |\n"
        "| control | 24,310 | 1,021 | 4.20% | 3.95% to 4.46% |\n"
        "| treatment | 24,150 | 1,111 | 4.60% | 4.34% to 4.87% |\n\n"
        "The first row is the control arm"
    ) in verdict
    assert "small counts" not in verdict.casefold()
    assert "Ship: closed because no Referee review ran (no_verdict)." in verdict
    assert "+0.40 pp (95% Wald interval +0.04 pp to +0.77 pp)" in verdict
    assert "pooled z test z 2.149, two-sided p 0.0316" in verdict
    assert len(PLAYER_LEVEL_CHECKS) >= 7 and all(what for _, what in PLAYER_LEVEL_CHECKS)
    for rule_id, _ in PLAYER_LEVEL_CHECKS:  # what a player-level review would have checked
        assert f"- {rule_id}: " in verdict
    # The names that are no topic are the ids of rules of Referee, which a sender looks up there.
    referee = {rule.id for rule in (*ALL_RULES, *RESULTS_RULES)}
    topics = {name for name, _ in PLAYER_LEVEL_CHECKS} - referee
    assert topics == {"outcome windows", "data contract", "CUPED"}
    # The Mapping: each cell with its label and location, the control, the metric, the allocation
    # with its quote and, for a table of several metrics, the key with its three sources.
    assert "`counts.control.units` = 24310 (document). Source: E2 (s.csv, B2" in mapping
    assert "label: units (control))." in mapping
    allocation = "`counts.allocation` = 0.5/0.5 (document). Source: E1 (brief.md, paragraph 1)."
    assert f'{allocation} Quote: "Assignment is random, 50/50".' in mapping
    assert "E3 (s.csv, C2 (row 2, column 'x'); label: successes (control)); E5 (s.csv" in mapping
    assert '"A success".' in mapping
    caveats = text_of(markdown, "What this does not tell you")
    assert CAVEAT_TEXT["units_basis"] in caveats and CAVEAT_TEXT["interval_method"] in caveats
    assert CAVEAT_TEXT["small_counts"] not in caveats


def test_a_counts_report_prints_the_difference_in_percentage_points() -> None:
    # 10% against 15% of 1,000 units each: SE = sqrt(.1 * .9 / 1000 + .15 * .85 / 1000) = 1.4748
    # pp, so the interval is 5.00 pp +- 1.96 * 1.4748 pp. At +0.40 pp, as in the report test above,
    # a slip of 1% in a printed figure rounds away; at this size each of the three shows it.
    markdown = render_markdown(counts_readout(counts_of((1000, 100), (1000, 150))))

    assert (
        "Difference, treatment minus control: +5.00 pp (95% Wald interval +2.11 pp to +7.89 pp)"
        in text_of(markdown, "No Referee verdict")
    )


@pytest.mark.parametrize(
    ("counts", "said", "key"),
    [
        pytest.param(
            counts_of((24310, 1021), (24150, 1111), None), "not run", None, id="no-allocation"
        ),
        pytest.param(counts_of((997, 127), (781, 109)), "FLAGGED", None, id="flagged"),
        pytest.param(
            counts_of((3000, 1021), (3500, 1111)), "FLAGGED", "payment", id="flagged-with-a-key"
        ),
        pytest.param(counts_of((40, 4), (60, 6)), "(exact test)", None, id="exact-test"),
        pytest.param(
            counts_of((40, 4), (60, 6), (0.9, 0.1)), "FLAGGED", None, id="flagged-and-small"
        ),
    ],
)
def test_the_sample_ratio_check_is_said_whatever_happened_to_it(
    counts: CountsRun, said: str, key: str | None
):
    keyed = Registered(path="counts.key", value=key or "", kind="document", cites=("E3",), quote="")
    markdown = render_markdown(
        counts_readout(counts, registered=(*counts_registered(counts), *([keyed] if key else [])))
    )
    verdict = text_of(markdown, "No Referee verdict")
    mapping = text_of(markdown, "Mapping")

    assert said in verdict
    assert "Ship: closed because no Referee review ran (no_verdict)." in verdict  # flagged too
    assert "effect table" not in verdict  # no reason is left out: no review read a table
    assert ("`counts.allocation`: not stated" in mapping) == (counts.allocation is None)
    if counts.srm is None:  # no document stated a split: why, and what to quote
        assert "no allocation was cited" in verdict and "50/50" in verdict
        assert "chi-square" not in verdict
    if counts.srm is not None and counts.srm.flagged:
        first = f"| control | {counts.control.units:,} | {counts.control.successes:,} |"
        assert f"| Arm | Units | Successes |\n| --- | ---: | ---: |\n{first}\n" in verdict
        assert "Rate" not in verdict
        assert f"chi-square {counts.srm.chi_square:.4f}" in verdict
        assert f"p {counts.srm.p_value:.4g}" in verdict and ". FLAGGED" in verdict
        assert "no rate, interval, difference or p value is shown" in verdict
        assert "figures read from an image are not cited either" in verdict
        assert "numbers a document states in its text are not withheld" in verdict
    else:
        assert "Rate" in verdict and "95% Wald interval" in verdict
    # With a key the units are those of the selected metric, which may be a step of a funnel that
    # the treatment changes: the flag says that they differ from the split, not that arms do.
    funnel = (
        "the units of the selected metric 'payment', which may be a funnel step that the "
        "treatment changes"
    )
    assert (funnel in verdict) is (key is not None)
    assert ("FLAGGED: the units differ from the stated split" in verdict) is (key is not None)
    assert ("FLAGGED: the arms are not the size the stated split promises" in verdict) is (
        key is None and said == "FLAGGED"
    )
    small = counts.small_count_threshold
    assert (CAVEAT_TEXT["small_counts"] in markdown) == (counts.treatment.successes < small)
    # Where the interval is printed, the line that says it can fall short.
    line = (
        f"Small counts: an arm has fewer than {small} successes or failures, so this interval "
        "can cover well under 95%."
    )
    flagged = counts.srm is not None and counts.srm.flagged
    near = "can cover well under 95%" in verdict
    assert near is (counts.treatment.successes < small and not flagged)
    assert line in verdict or not near


def test_a_counts_readout_that_stopped_for_answers_has_the_counts_headline() -> None:
    def headline(path: str) -> bool:
        markdown = render_markdown(answers_readout(Question(kind="ambiguous", path=path, text="?")))
        assert markdown.split("\n")[2].startswith("NEEDS ANSWERS")
        return "Counts-level readout: no Referee verdict." in markdown

    assert [headline(p) for p in ("counts", "counts.arms", "counts.key")] == [True] * 3
    other = ("data", "data.exported_at_utc", "arms[0].allocation", "counts_total")  # not counts
    assert [headline(p) for p in other] == [False] * 4


# ----------------------------------------------------------------------------- hostile text


# Invisible characters are written by number, so that the source file holds none.
LINE_SEPARATOR, ZERO_WIDTH_SPACE, RIGHT_TO_LEFT = chr(0x2028), chr(0x200B), chr(0x202E)
WORD_JOINER, BYTE_ORDER_MARK = chr(0x2060), chr(0xFEFF)
# Drawn as nothing or as a blank: one character of every range of the default-ignorable code points
# and the Braille blank (the variation selectors and the Hangul fillers are no format characters).
BLANK_LOOKING = "".join(BLANK_CHARACTERS)
HOSTILE = {
    "block-markers": "- injected item\n1. numbered\n+ plus\n> quoted\n# Injected heading",
    "links-and-images": "[click here](http://evil.example) ![logo](http://evil.example/x.png)",
    "html": "<img src=x onerror=alert(1)><b>bold</b>",
    "backticks": "x`` ` ``` y",
    "table-bar": "a | b |\n| --- | --- |",
    "newline": f"one\r\ntwo{LINE_SEPARATOR}three\x85four\n## Two",
    "control-zero-width-and-blank-looking": (
        f"a\x1b[31m\x00b{ZERO_WIDTH_SPACE}c{RIGHT_TO_LEFT}d{WORD_JOINER}e{BYTE_ORDER_MARK}\x07\tf"
        f"g{BLANK_LOOKING}h"
    ),
    "lone-surrogate": "x\ud800y",
    "emphasis": "*bold* ~~struck~~ __under__ _it_",
    "backslash": "\\[click\\](http://evil.example) and a last one\\",
    # a renderer turns a reference into the character, here a digit, a sign and a tag
    "character-references": "&#x39;&#x39;.5&#x25; &amp; &lt;b&gt;bold&lt;/b&gt; &#10;&#35; heading",
}
BLOCKS = (
    ("heading", re.compile(r"\s{0,3}#{1,6}(\s|$)")),
    ("quote", re.compile(r"\s{0,3}>")),
    ("fence", re.compile(r"\s{0,3}(`{3,}|~{3,})")),
    ("rule", re.compile(r"\s{0,3}([-*_])(\s*\1){2,}\s*$")),
    ("item", re.compile(r"\s*([-+*]|\d{1,9}[.)])(\s|$)")),
    ("table", re.compile(r"\s{0,3}\|")),
    ("html", re.compile(r"\s{0,3}<")),
)
INLINE = "`*~[]<>|&"
INVISIBLE = ("Cc", "Cf", "Zl", "Zp", "Cs")


def written(char: str) -> str:
    """The escape of a hidden character: \\uXXXX, and \\UXXXXXXXX above U+FFFF."""
    return f"\\u{ord(char):04x}" if ord(char) <= 0xFFFF else f"\\U{ord(char):08x}"


def kind(line: str) -> str:
    """What Markdown makes of a line, by its start."""
    if not line.strip():
        return "blank"
    return next((name for name, pattern in BLOCKS if pattern.match(line)), "text")


def live_marks(line: str) -> list[str]:
    """The characters that start an inline construct and that nothing protects: a backslash
    protects the next character, and a code span (its backticks count) holds its content as text."""
    found, protected, in_span = [], False, False
    for char in line:
        if protected:
            protected = False
        elif char == "\\" and not in_span:
            protected = True
        elif char == "`":
            found.append(char)
            in_span = not in_span
        elif char in INLINE and not in_span:
            found.append(char)
    return found


def shape(markdown: str) -> list[tuple[str, list[str]]]:
    """The structure of a report: for each line what it is and which inline marks are live."""
    return [(kind(line), live_marks(line)) for line in markdown.split("\n")]


def hostile_player(text: str) -> Readout:
    """A per-player readout with the string planted in every place a sender or a model writes, in
    Referee's views too: the arm names of the spec come from the brief and the words of a finding
    are edited (the run is caution, so the warnings are listed under Conclusions)."""
    run = caution_run()
    names = (text, f"{text} 2")
    arms = tuple(dataclasses.replace(a, name=n) for a, n in zip(run.spec.arms, names, strict=True))
    rows = tuple(dataclasses.replace(row, arm=text) for row in run.effect.rows)
    effect = dataclasses.replace(
        run.effect, population=text, metric=text, rows=rows, left_out=dict.fromkeys(names, 3)
    )
    findings = tuple(
        dataclasses.replace(f, title=text, remediation=text) if f.review == "results" else f
        for f in run.findings
    )
    run = dataclasses.replace(
        run,
        experiment_id=text,
        spec=dataclasses.replace(run.spec, arms=arms),
        effect=effect,
        findings=findings,
    )
    entry = build_ledger([fact(text, text, f"C3 (row 3, column '{text}')", file=text)])
    sentences = (
        say("S1", "observations", text, cites=("E1", "E99")),
        say("S2", "reasons", text, label="hypothesis", test=text),
        say("S3", "conclusions", text),
        say("S4", "recommendations", text, action="hold"),
    )
    problem = Problem(code="V2", where="S5", message=text)
    lost = Dropped(sentence=say("S5", "conclusions", text, test=text), problems=(problem,))
    table = TableSource(file=text, columns={"arm": text})
    return player_readout(
        run,
        sentences,
        dropped=[lost],
        ledger=entry,
        inputs=(InputRecord(file=text, sha256=HASH, bytes=1, kind="csv"),),
        registered=(Registered(path=text, value=text, kind="document", cites=("E1",), quote=text),),
        data_map=DataMap(experiment_id=text, assignments=table, exposures=table, outcomes=table),
        assumptions=(text,),
        logs=(log(attempt("image", "{}", subject=text)),),
    )


def hostile_answers(text: str) -> Readout:
    return answers_readout(Question(kind="ambiguous", path=text, text=text), assumptions=(text,))


def hostile_counts(text: str, *, flagged: bool = False) -> Readout:
    """A per-arm summary whose arm names, key, other key values, and cell label and location (a
    quoted CSV header with a line break and a heading in it) are the string; the counts of a
    flagged check print a smaller table."""
    control, treatment = ((997, 127), (781, 109)) if flagged else ((24310, 1021), (24150, 1111))
    counts = counts_of(control, treatment, names=(text, f"{text} 2"))
    cell = fact(text, text, f"C3 (row 3, column '{text}')", file="s.csv", value=1021.0)
    key = Registered(path="counts.key", value=text, kind="document", cites=("E1",), quote=text)
    other = f"the table also holds rows under other values of the key's column ('{text}')"
    return counts_readout(
        counts,
        ledger=build_ledger([cell]),
        registered=(key,),
        assumptions=(other,),
        kept=DraftReport(sentences=(say("S1", "observations", text),)),
    )


def hostile_flagged(text: str) -> Readout:
    return hostile_counts(text, flagged=True)


@pytest.mark.parametrize("name", HOSTILE)
def test_hostile_text_cannot_make_structure(name: str) -> None:
    text = HOSTILE[name]
    escaped = escape_prose(text)
    # By itself: one line that no block syntax can start and no inline mark can open.
    assert "\n" not in escaped and kind(escaped) in ("text", "blank") and live_marks(escaped) == []
    assert not any(unicodedata.category(char) in INVISIBLE for char in escaped)

    for build in (hostile_player, hostile_answers, hostile_counts, hostile_flagged):
        plain, hostile = render_markdown(build("plain text")), render_markdown(build(text))
        assert shape(hostile) == shape(plain), build.__name__  # the same lines, the same live marks
        assert not any(unicodedata.category(c) in INVISIBLE for c in hostile if c != "\n")
        assert not any(c in BLANK_LOOKING for c in hostile)
        hostile.encode("utf-8")  # a lone surrogate must not make the file unwritable
    if name == "control-zero-width-and-blank-looking":
        assert "\\u200b" in escaped and "\\u202e" in escaped and "\\u001b" in escaped
        assert all(written(c) in escaped for c in BLANK_LOOKING)
    if name == "lone-surrogate":
        assert "\\ud800" in escaped


ESCAPE = re.compile(r"\\u([0-9a-f]{4})|\\U([0-9a-f]{8})")  # the two forms


@pytest.mark.parametrize(
    ("char", "escape"),
    [
        pytest.param("\U000e0100", "\\U000e0100", id="a-variation-selector-of-the-supplement"),
        pytest.param("\U000e0001", "\\U000e0001", id="a-language-tag"),
        pytest.param("\U0001d173", "\\U0001d173", id="a-musical-beam-control"),
        pytest.param("\u200b", "\\u200b", id="a-zero-width-space"),
        pytest.param("\u3164", "\\u3164", id="the-hangul-filler"),
    ],
)
def test_a_hidden_character_is_written_as_the_escape_that_reads_back_as_it(
    char: str, escape: str
) -> None:
    for shown in (escape_prose(f"a{char}b"), in_a_code_span(f"a{char}b")):
        found = ESCAPE.findall(shown)
        assert len(found) == 1 and chr(int(found[0][0] or found[0][1], 16)) == char
        assert escape in shown and char not in shown


def in_a_code_span(text: str) -> str:
    """The line of the Questions section that writes a path, which is a code span."""
    markdown = render_markdown(answers_readout(Question(kind="missing", path=text, text="t")))
    (line,) = [line for line in markdown.split("\n") if line.startswith("- missing, ")]
    return line


@pytest.mark.parametrize(
    ("text", "shown"),
    [
        ("variant_b and purchases_7d", "variant_b and purchases_7d"),  # identifiers stay readable
        ("2024. a year", "2024\\. a year"),
        ("1) first", "1\\) first"),
        ("- item", "\\- item"),
        ("---", "\\---"),
        ("## Two", "\\## Two"),
        ("  indented  ", "indented"),
        ("_open and close_", "\\_open and close\\_"),
    ],
)
def test_prose_escaping_keeps_what_a_reader_needs(text: str, shown: str) -> None:
    assert escape_prose(text) == shown


# ----------------------------------------------------------------------------- structure and flags


def test_sections_come_in_the_contract_order_and_only_where_there_is_something_to_say() -> None:
    run = clean_run()
    kept = [say("S1", "observations", "Control had 400 assigned players.", cites=("E2",))]
    lost = Dropped(
        sentence=say("S2", "conclusions", "It worked."),
        problems=(Problem(code="V5", where="S2", message="causal wording"),),
    )
    full = render_markdown(player_readout(run, kept, dropped=[lost]))
    kept_only = render_markdown(player_readout(run, kept))
    summary = render_markdown(counts_readout(counts_of((24310, 1021), (24150, 1111))))
    question = Question(kind="missing", path="data", text="Send it.")
    answers = render_markdown(answers_readout(question))

    model = ["Observations", "Reasons", "Conclusions", "Recommendations"]
    tail = ["What this does not tell you", "Provenance"]
    assert headings(full) == [
        "Inputs",
        "Mapping",
        "Referee's verdict",
        *model,
        "Not supported",
        *tail,
    ]
    assert "Not supported" not in headings(kept_only)  # only when a sentence was dropped
    assert f"- brief.md: text, 1,234 bytes, sha256 {HASH}" in section(full, "Inputs")
    assert f"- assignments.csv: csv, 56,789 bytes, sha256 {HASH[::-1]}" in section(full, "Inputs")
    limits = text_of(full, "What this does not tell you")  # then the limits of the verifier
    for phrase in (
        "belongs to the arm or the metric",
        "is relevant to the sentence",
        "in other words",
    ):
        assert phrase in limits
    assert "reading of the image is not checked" in limits
    assert headings(summary) == ["Inputs", "Mapping", "No Referee verdict", *model, *tail]
    assert headings(answers) == ["Inputs", "Mapping", "Questions", "Provenance"]  # questions only
    assert "NEEDS ANSWERS" in answers.split("\n")[2] and "- missing, `data`: Send it." in answers
    assert full.startswith("# Analyst's IV readout\n") and full.endswith("\n")
    assert "1 sentence(s)" in full.split("\n")[2] and "Not supported" in full.split("\n")[2]


def one_dropped() -> tuple[Dropped, ...]:
    problem = Problem(code="V5", where="S2", message="causal wording")
    return (Dropped(sentence=say("S2", "conclusions", "It worked."), problems=(problem,)),)


SUMMARY_COUNTS = counts_of((24310, 1021), (24150, 1111))
FLAGGED_COUNTS = counts_of((24310, 1021), (28000, 1111))  # chi-square 260.2963 against 50/50


@pytest.mark.parametrize(
    ("readout", "headline"),
    [
        pytest.param(
            player_readout(committed_run()),
            "Results review: invalid. Design review: revise. Every sentence below passed the "
            "checks; that is not a verdict on the experiment.",
            id="a-run-with-a-verdict-says-it-before-that-its-sentences-passed",
        ),
        pytest.param(
            player_readout(clean_run(), dropped=one_dropped()),
            "Results review: clear. Design review: proceed. 1 sentence(s) failed the checks after "
            "the repairs and are listed under Not supported; that is not a verdict on the "
            "experiment.",
            id="and-when-a-sentence-was-dropped",
        ),
        pytest.param(
            counts_readout(SUMMARY_COUNTS),
            "OK: every sentence below passed the checks. That is not a verdict on the experiment.",
            id="a-summary-has-no-verdict-to-say",
        ),
        pytest.param(
            counts_readout(SUMMARY_COUNTS, status="trimmed", dropped=one_dropped()),
            "TRIMMED: 1 sentence(s) failed the checks after the repairs and are listed under Not "
            "supported. That is not a verdict on the experiment.",
            id="a-summary-with-a-dropped-sentence",
        ),
        # A summary whose sample ratio check flagged shows no effect, and says so first, as a
        # verdict of invalid does: a reader who stops at the first line is not told OK.
        pytest.param(
            counts_readout(FLAGGED_COUNTS),
            "Sample ratio check: FLAGGED. No effect is shown. Every sentence below passed the "
            "checks; that is not a verdict on the experiment.",
            id="a-summary-whose-sample-ratio-check-flagged",
        ),
        pytest.param(
            counts_readout(FLAGGED_COUNTS, status="trimmed", dropped=one_dropped()),
            "Sample ratio check: FLAGGED. No effect is shown. 1 sentence(s) failed the checks "
            "after the repairs and are listed under Not supported; that is not a verdict on the "
            "experiment.",
            id="a-flagged-summary-with-a-dropped-sentence",
        ),
    ],
)
def test_the_headline_says_what_referee_found_before_that_the_sentences_passed(
    readout: Readout, headline: str
) -> None:
    assert render_markdown(readout).split("\n")[2] == headline


@pytest.mark.parametrize(
    ("p_value", "shown", "outcome"),
    [
        pytest.param(0.00099999, "0.00099999", "FLAGGED", id="just-below-the-threshold"),
        pytest.param(0.000999999, "0.000999999", "FLAGGED", id="a-millionth-below-it"),
        pytest.param(0.001, "0.001", "Not flagged", id="at-the-threshold"),
        pytest.param(0.0010001, "0.0010001", "Not flagged", id="just-above-it"),
    ],
)
def test_a_p_value_beside_a_verdict_word_is_told_from_the_threshold_of_that_word(
    p_value: float, shown: str, outcome: str
) -> None:
    counts = counts_of((1000, 80), (1000, 70))
    srm = dataclasses.replace(counts.srm, p_value=p_value, flagged=p_value < SRM_ALPHA)

    markdown = render_markdown(counts_readout(dataclasses.replace(counts, srm=srm)))

    assert f"p {shown}. {outcome}" in text_of(markdown, "No Referee verdict")


def test_a_p_value_that_underflowed_is_not_printed_as_zero_on_the_counts_path_either() -> None:
    counts = counts_of((10_000_000, 1_000_000), (10_000_000, 5_000_000))
    assert counts.difference.p_value == 0.0

    verdict = text_of(render_markdown(counts_readout(counts)), "No Referee verdict")

    assert "two-sided p below 1e-300." in verdict
    assert json.loads(render_json(counts_readout(counts)))["counts"]["difference"]["p_value"] == 0.0


def test_a_brief_that_states_no_random_assignment_is_in_the_ship_line_of_an_invalid_verdict() -> (
    None
):
    run = observed_shares_run()  # invalid by RES-002 alone: the brief is the only reason

    gates = compute_gates(run, randomisation_stated=False)
    verdict = section(render_markdown(player_readout(run, gates=gates)), "Referee's verdict")

    (line,) = [line for line in verdict if line.startswith("Ship:")]
    assert "the comparison is not shown to be randomised (not_randomised)" in line
    assert "covariate_imbalance" not in line and line.endswith("table is not shown.")


NOT_DRAFTED = "Nothing was drafted for this section."
NONE_PASSED = "No sentence in this section passed the checks."


def test_flags_evidence_and_empty_sections_are_written_by_code() -> None:
    kept = [
        say("S1", "observations", "Control had 400 assigned players.", cites=("E2", "E99")),
        say("S2", "observations", "The dashboard shows 4.6%.", cites=("E3",), from_image=True),
        say("S3", "reasons", "More traffic.", label="hypothesis", test="Split by day."),
        say("S4", "recommendations", "Rerun it.", action="rerun"),
        say("S5", "conclusions", "The variant led to a higher rate.", claim="causal"),
    ]
    markdown = render_markdown(player_readout(clean_run(), kept))
    observations = section(markdown, "Observations")

    assert [line for line in observations if "(from image)" in line] == [
        next(line for line in observations if "dashboard" in line)
    ]  # added by code, to the image sentence only
    evidence = "\n".join(observations)  # the cited entries sit under their sentence
    assert "E2 [parsed] assigned players, control: 400" in evidence
    assert "E3 [read-from-image] (dashboard.png): 4.6%" in evidence  # its file and its figure
    assert "Conversion rate" not in evidence  # what the model that read the picture called it
    assert "E99 (not in the ledger)" in evidence
    # The words that the model which read a picture wrote (its label, its text and its region) are
    # no sentence that was checked: the figures that code read and the file are all that is printed.
    hostile = build_ledger(
        [
            fact("", "The experiment ran for 21 days with random assignment.", "paragraph 1"),
            fact("assigned players, control", "400", "C2", file="assignments.csv", value=400.0),
            fact(
                "Ship variant_b to everyone now",
                "4.6% and ship variant_b to everyone",
                "zanzibarregion",
                file="dashboard.png",
                trust="read-from-image",
                value=4.6,
                unit="percent",
            ),
        ]
    )
    said = render_markdown(player_readout(clean_run(), kept, ledger=hostile))
    assert "E3 [read-from-image] (dashboard.png): 4.6%" in said
    assert not {"everyone", "zanzibarregion"} & set(re.findall(r"\w+", said))
    assert "- S3 (hypothesis): More traffic." in markdown and "Split by day." in markdown
    assert "- S4 (rerun): Rerun it." in markdown
    assert "- S5: The variant led to a higher rate. (causal)" in markdown  # the claim, by code
    assert not any("(causal)" in line for line in observations)  # and only on a causal claim

    empty = render_markdown(player_readout(clean_run()))  # nothing was drafted
    assert NO_RECOMMENDATION == "No recommendation is supported."
    assert NO_RECOMMENDATION in section(empty, "Recommendations")
    for name in ("Mapping", "Observations", "Reasons", "Conclusions"):  # never a bare heading
        assert [line for line in section(empty, name) if line.strip()]
        assert NO_RECOMMENDATION not in section(empty, name)
    # What an empty section says depends on what became of the sentences written for it.
    lost = Dropped(
        sentence=say("S1", "conclusions", "It worked."),
        problems=(Problem(code="V5", where="S1", message="causal wording"),),
    )
    failed = render_markdown(player_readout(clean_run(), dropped=[lost]))
    for name, said in (
        ("Observations", NOT_DRAFTED),
        ("Reasons", NOT_DRAFTED),
        ("Conclusions", NONE_PASSED),
    ):
        assert section(failed, name)[1] == said
    for name in ("Observations", "Reasons", "Conclusions"):
        assert section(empty, name)[1] == NOT_DRAFTED


CUT = " ... (cut here; readout.json has the whole entry)"
DETAIL = (
    "The brief describes the offer page, the audience, the schedule and the owner of the test. "
)
ALPHA = "The registered alpha is 0.05 for this test."
DURATION = "The planned duration is 21 days."
BOTH = "The registered alpha is 0.05 and the planned duration is 21 days."
STATES = "The brief states a planned duration of 21 days."
# Two sentences of 200 characters, each with a figure: the room of a cut entry holds one of them.
FIRST = "The registered alpha is 0.05 " + "and so on " * 17 + "and so on."
SECOND = "The planned duration is 21 days " + "and so on " * 16 + "and so on."
# Two sentences with a figure each, of 150 and 149 characters: with the space between them they fill
# the room to the character. A sentence before them and one after make the entry longer than that.
SHORT = "The brief is short. "
SNUG_ALPHA = "The registered alpha is 0.05 " + "x" * 120 + "."
SNUG_DURATION = "The planned duration is 21 days " + "x" * 116 + "."
NO_MORE = " The brief says no more."
# An entry of 480 characters in one run-on sentence that says the duration at its end.
RUN_ON = "word " * 100 + "and the planned duration is 21 days" + " word" * 20
# The same, with the digits of the figure written earlier inside another number (2021, 0.21, 15%),
# as a character reference or in full-width digits: the window is where the figure is.
PAD = "and so on, " * 38
RUN_ON_AFTER_2021 = "In the 2021 season and the 1210 test the arms were set up, " + PAD
RUN_ON_AFTER_2021 += "and the planned duration is 21 days. Short."
RUN_ON_AFTER_021 = "The share of returning players was 0.21 at the start, " + PAD
RUN_ON_AFTER_021 += "and the planned duration is 21 days. Short."
RUN_ON_AFTER_15 = "The share of returning players was 15% at the start, " + PAD
RUN_ON_AFTER_15 += "and the lift was 5% overall. Short."
RUN_ON_REFERENCE = PAD + "the planned duration is &#50;&#49; days. Short."
RUN_ON_FULL_WIDTH = PAD + "the planned duration is \uff12\uff11 days. Short."
# A run-on sentence of 1,035 characters with the figure in its middle: the room holds the 150
# characters before the figure and the figure with the 150 after it.
RUN_ON_MIDDLE = "word " * 100 + "and the planned duration is 21 days" + " word" * 100
MIDDLE_FROM = RUN_ON_MIDDLE.index("21") - ENTRY_TEXT_CHARS // 2


@pytest.mark.parametrize(
    ("entry", "says", "shown"),
    [
        pytest.param(
            "x" * ENTRY_TEXT_CHARS, "The brief is long.", "x" * ENTRY_TEXT_CHARS, id="whole"
        ),
        pytest.param(
            "x" * (ENTRY_TEXT_CHARS + 1),
            "The brief is long.",
            "x" * ENTRY_TEXT_CHARS + CUT,
            id="cut",
        ),
        # A long entry is cut around the sentences that hold a figure the sentence states, so that a
        # reader can check the number under the sentence without opening readout.json.
        pytest.param(
            DETAIL * 4 + DURATION, STATES, "... " + DURATION + CUT, id="the-sentence-that-has-it"
        ),
        pytest.param(
            ALPHA + " " + DETAIL * 4 + DURATION,
            "The alpha is 0.05 and the duration is 21 days.",
            ALPHA + " ... " + DURATION + CUT,
            id="two-figures-in-two-far-apart-sentences",
        ),
        pytest.param(
            FIRST + " " + SECOND,
            "The alpha is 0.05 and the duration is 21 days.",
            FIRST + CUT,
            id="what-does-not-fit-in-the-room-is-left-out",
        ),
        # A sentence of the entry that holds two of the figures is printed once, and the sentences
        # that hold them come in the order of the entry, not of the sentence that states them.
        pytest.param(
            DETAIL * 4 + BOTH,
            "The alpha is 0.05 and the duration is 21 days.",
            "... " + BOTH + CUT,
            id="a-sentence-that-holds-two-figures-is-printed-once",
        ),
        pytest.param(
            ALPHA + " " + DETAIL * 4 + DURATION,
            "The duration is 21 days and the alpha is 0.05.",
            ALPHA + " ... " + DURATION + CUT,
            id="the-sentences-come-in-the-order-of-the-entry",
        ),
        pytest.param(
            DETAIL * 4 + DURATION,
            "The brief states a planned duration of 7 days.",
            (DETAIL * 4)[:ENTRY_TEXT_CHARS] + CUT,
            id="a-figure-that-the-entry-does-not-have-is-the-first-characters",
        ),
        pytest.param(RUN_ON, STATES, None, id="a-sentence-longer-than-the-cut-is-cut-around-it"),
        pytest.param(
            RUN_ON_MIDDLE,
            STATES,
            "... " + RUN_ON_MIDDLE[MIDDLE_FROM:][:ENTRY_TEXT_CHARS] + CUT,
            id="a-figure-in-the-middle-of-a-long-sentence-has-room-on-both-sides",
        ),
        pytest.param(
            RUN_ON_AFTER_2021, STATES, None, id="the-digits-first-stand-inside-2021-and-1210"
        ),
        pytest.param(RUN_ON_AFTER_021, STATES, None, id="the-digits-first-stand-inside-0.21"),
        pytest.param(
            RUN_ON_AFTER_15,
            "The lift was 5% overall.",
            None,
            id="the-digits-first-stand-inside-15-percent",
        ),
        pytest.param(RUN_ON_REFERENCE, STATES, None, id="the-digits-are-a-character-reference"),
        pytest.param(RUN_ON_FULL_WIDTH, STATES, None, id="the-digits-are-full-width"),
        # Two sentences that fill the room to the character are both printed, joined by a space,
        # after the dots for the sentence before them; one character more and the second is dropped.
        pytest.param(
            SHORT + SNUG_ALPHA + " " + SNUG_DURATION + NO_MORE,
            "The alpha is 0.05 and the duration is 21 days.",
            "... " + SNUG_ALPHA + " " + SNUG_DURATION + CUT,
            id="two-sentences-that-fill-the-room-to-the-character-are-both-printed",
        ),
        pytest.param(
            SHORT + SNUG_ALPHA + " The planned duration is 21 days " + "x" * 117 + "." + NO_MORE,
            "The alpha is 0.05 and the duration is 21 days.",
            "... " + SNUG_ALPHA + CUT,
            id="one-character-more-and-the-second-is-left-out",
        ),
    ],
)
def test_a_cited_entry_is_printed_once_and_a_long_one_is_cut_where_the_figure_is(
    entry: str, says: str, shown: str | None
) -> None:
    ledger = build_ledger([fact("", entry, "paragraph 1")])
    # A sentence that cites the same entry many times (the checks refuse it, so this is what the
    # report would do if one ever got through): the cite list is short whatever the entry is.
    loop = say("S1", "observations", says, cites=("E1",) * 200)
    lines = section(
        render_markdown(player_readout(clean_run(), [loop], ledger=ledger)), "Observations"
    )

    (line,) = [line for line in lines if line.startswith("  - E1 ")]
    text = line.removeprefix("  - E1 [parsed] ")
    if shown is not None:
        assert text == shown
    else:  # the run-on sentence: some of it, around the figure that the sentence states
        assert text.endswith(CUT) and len(text) < ENTRY_TEXT_CHARS + 100
        assert [f for f in scan(says) if not any(agrees(f, other) for other in scan(text))] == []


@pytest.mark.parametrize(
    ("figures", "cut"),
    [
        # What the line holds is "(dashboard.png): " and the figures that code reads in the text of
        # the entry: the room of an entry exactly (17 + 57 * 3 + 56 * 2), and one character more.
        pytest.param(["46%"] * 57, False, id="whole"),
        pytest.param(["46%"] * 56 + ["146%"], True, id="cut"),
    ],
)
def test_a_figure_read_from_a_picture_is_cut_at_the_room_of_an_entry_too(
    figures: list[str], cut: bool
) -> None:
    picture = fact(
        "Rates", " ".join(figures), "top-right card", file="dashboard.png", trust="read-from-image"
    )
    said = say("S1", "observations", "The dashboard shows 46%.", from_image=True)
    lines = section(
        render_markdown(player_readout(clean_run(), [said], ledger=build_ledger([picture]))),
        "Observations",
    )

    (line,) = [line for line in lines if line.startswith("  - E1 ")]
    printed = "(dashboard.png): " + ", ".join(figures)
    expected = printed[:ENTRY_TEXT_CHARS] + CUT if cut else printed
    assert line.removeprefix("  - E1 [read-from-image] ") == expected


def test_a_long_entry_is_cut_around_the_figure_of_the_test_of_a_hypothesis_too() -> None:
    ledger = build_ledger([fact("", DETAIL * 4 + DURATION, "paragraph 1")])
    held = say(
        "S1",
        "reasons",
        "The effect may fade.",
        label="hypothesis",
        test="Rerun the test for 21 days and compare the weeks.",
    )

    lines = section(render_markdown(player_readout(clean_run(), [held], ledger=ledger)), "Reasons")

    (line,) = [line for line in lines if line.startswith("  - E1 ")]
    assert line.removeprefix("  - E1 [parsed] ") == "... " + DURATION + CUT


def test_provenance_lists_every_attempt_as_the_progress_line_does() -> None:
    run = clean_run()
    usage = {"input_tokens": 5, "output_tokens": 7}
    problem = Problem(code="IMAGE", where="figures[0]", message="a figure is unclear")
    logs = (
        log(attempt("image", "{}", subject="dash.png", problems=[problem])),
        log(attempt("map", "{}", usage=usage), attempt("map", "{}", 2)),
    )
    for origin, said in (
        ("hand-written", "replayed from hand-written replay files; no model was called"),
        (None, "from a live model call"),
    ):
        markdown = render_markdown(player_readout(run, logs=logs, replay_origin=origin))
        provenance = text_of(markdown, "Provenance")
        assert said in provenance
    for line in (
        "- image dash.png attempt 1: 1 problem(s) to repair",
        "- map attempt 1: no problems (5 in, 7 out)",
        "- map attempt 2: no problems",
        "- Analyst's IV 0.1.0",
        f"- Referee {run.referee_version}",
        f"- Experiment {run.experiment_id}, spec fingerprint sha256:{run.spec.sha256}",
    ):
        assert line in provenance.split("\n")
    assert "a figure is unclear" not in markdown  # counts, never problem text


# ----------------------------------------------------------------------------- JSON and files


KEYS = {
    "report": "report_version analyst_iv_version referee_version status replay_origin inputs"
    " mapping referee counts gates ledger sentences dropped verification attempts",
    "input": "file kind bytes sha256",
    "mapping": "registered data_map assumptions questions",
    "registered": "path value kind cites quote",
    "data_map": "experiment_id assignments exposures outcomes",
    "table": "file columns",
    "question": "kind path text",
    "referee": "experiment_id spec_sha256 verdict design_recommendation blocking_rule_ids"
    " design_blocking_rule_ids findings summary_lines as_of_time",
    "finding": "review rule_id severity title why_it_matters remediation",
    "gates": "verdict design_recommendation effect_withheld randomised primary_significant"
    " causal_allowed ship_allowed allowed_actions ship_blockers causal_blockers caveats"
    " significance",
    "significance": "arm significant row reason",
    "ledger": "id label text value unit file location trust withheld",
    "sentence": "id section text cites from_image label test claim action",
    "dropped": "sentence problems",
    "problem": "code where message",
    "verification": "rules problems_left blockers_missing",
    "log": "task subject attempts",
    "attempt": "number model usage answer problems feedback_sent",
    "counts": "control treatment allocation sample_ratio rates difference small_count_threshold",
    "arm": "name units successes",
    "sample_ratio": "observed expected chi_square degrees_of_freedom p_value method flagged",
    "rate": "rate ci_low ci_high",
    "difference": "difference ci_low ci_high z_statistic p_value confidence",
}


def has_keys(node: dict[str, Any], name: str) -> bool:
    return list(node) == KEYS[name].split()


def test_the_json_has_the_keys_of_the_contract_in_order() -> None:
    problem = Problem(code="V5", where="S2", message="causal wording")
    lost = Dropped(sentence=say("S2", "conclusions", "It worked."), problems=(problem,))
    table = TableSource(file="a.csv", columns={"arm": "g"})
    readout = player_readout(
        clean_run(),
        [say("S1", "observations", "Control had 400 assigned players.", cites=("E2",))],
        dropped=[lost],
        data_map=DataMap(experiment_id="e", assignments=table, exposures=table, outcomes=table),
        registered=(Registered(path="title", value="x", kind="inferred", cites=(), quote=""),),
        questions=(Question(kind="missing", path="data", text="t"),),
        logs=(log(attempt("draft", "{}")),),
    )
    raw = render_json(readout)
    report = json.loads(raw)

    assert raw.isascii() and raw.endswith("}\n") and raw.split("\n")[1].startswith('  "')
    assert has_keys(report, "report") and has_keys(report["inputs"][0], "input")
    mapping = report["mapping"]
    assert has_keys(mapping, "mapping") and has_keys(mapping["registered"][0], "registered")
    assert has_keys(mapping["data_map"], "data_map")
    assert has_keys(mapping["data_map"]["exposures"], "table")
    assert has_keys(mapping["questions"][0], "question")
    assert has_keys(report["referee"], "referee")
    assert has_keys(report["referee"]["findings"][0], "finding")
    assert has_keys(report["gates"], "gates")
    assert has_keys(report["gates"]["significance"][0], "significance")
    assert has_keys(report["ledger"][0], "ledger") and has_keys(report["sentences"][0], "sentence")
    assert has_keys(report["dropped"][0], "dropped")
    assert has_keys(report["dropped"][0]["sentence"], "sentence")
    assert has_keys(report["dropped"][0]["problems"][0], "problem")
    assert has_keys(report["verification"], "verification")
    assert has_keys(report["attempts"][0], "log")
    assert has_keys(report["attempts"][0]["attempts"][0], "attempt")

    summary = json.loads(render_json(counts_readout(counts_of((24310, 1021), (24150, 1111)))))
    assert has_keys(summary["counts"], "counts") and has_keys(summary["counts"]["control"], "arm")
    assert has_keys(summary["counts"]["sample_ratio"], "sample_ratio")
    assert has_keys(summary["counts"]["rates"]["control"], "rate")
    assert has_keys(summary["counts"]["difference"], "difference")


def test_the_json_holds_what_the_report_says() -> None:
    run = clean_run()
    kept = [say("S1", "observations", "Café ☃ banner: 400 players.", cites=("E2",))]
    problem = Problem(code="V5", where="S2", message="causal wording")
    lost = Dropped(sentence=say("S2", "conclusions", "It worked."), problems=(problem,))
    usage = {"input_tokens": 5, "output_tokens": 7}
    logs = (log(attempt("draft", "{}", usage=usage)),)
    raw = render_json(player_readout(run, kept, dropped=[lost], logs=logs))
    report = json.loads(raw, parse_constant=lambda name: pytest.fail(f"{name} in the JSON"))

    assert raw.isascii() and report["sentences"][0]["text"] == "Café ☃ banner: 400 players."
    assert (report["report_version"], report["status"], report["counts"]) == (1, "trimmed", None)
    referee = report["referee"]  # Referee's own words, field by field
    assert (referee["experiment_id"], referee["spec_sha256"]) == (
        run.experiment_id,
        run.spec.sha256,
    )
    assert (referee["verdict"], referee["design_recommendation"]) == (
        run.verdict,
        run.design_recommendation,
    )
    assert referee["as_of_time"] == run.population.as_of_time
    assert referee["summary_lines"] == list(run.summary_lines)
    assert referee["findings"] == [
        {key: getattr(found, key) for key in KEYS["finding"].split()} for found in run.findings
    ]
    assert report["dropped"][0]["problems"][0]["message"] == "causal wording"  # nothing withheld
    first = report["attempts"][0]["attempts"][0]  # the raw answer, so a live run can be audited
    assert (first["answer"], first["usage"], first["model"]) == (
        "{}",
        usage,
        "replay (hand-written)",
    )
    assert report["verification"] == {
        "rules": [f"V{n}" for n in range(1, 10)],
        "problems_left": [],
        "blockers_missing": [],
    }
    # V8 is re-run on the final text: a blocker that has no finding is listed.
    base = committed_run()
    findings = tuple(f for f in base.findings if f.rule_id != "RES-001")
    gone = json.loads(render_json(player_readout(dataclasses.replace(base, findings=findings))))
    assert gone["verification"]["blockers_missing"] == ["RES-001"]

    counts = counts_of((24310, 1021), (24150, 1111))
    summary = json.loads(render_json(counts_readout(counts)))
    assert summary["counts"]["allocation"] == [0.5, 0.5]
    assert summary["counts"]["small_count_threshold"] == counts.small_count_threshold
    assert summary["counts"]["difference"]["difference"] == counts.difference.difference
    assert {arm: rate["rate"] for arm, rate in summary["counts"]["rates"].items()} == {
        "control": counts.control_rate.rate,
        "treatment": counts.treatment_rate.rate,
    }
    assert summary["verification"]["rules"] == [f"V{n}" for n in (*range(1, 8), 9)]  # no V8
    assert summary["referee"] is None and summary["gates"]["verdict"] == "none"
    assert (summary["gates"]["randomised"], summary["gates"]["primary_significant"]) == (None, None)
    assert "+0.40 pp" in render_markdown(counts_readout(counts))  # the Markdown agrees
    broken = dataclasses.replace(counts.difference, z_statistic=float("nan"))
    with pytest.raises(ValueError, match="not JSON compliant"):  # no NaN in a file
        render_json(counts_readout(dataclasses.replace(counts, difference=broken)))

    asked = Question(kind="missing", path="counts", text="?")
    mapped = attempt(
        "map", '{"status": "missing"}', problems=[Problem(code="MAP", where="a", message="b")]
    )
    stopped = json.loads(render_json(answers_readout(asked, logs=(log(mapped),))))
    assert (stopped["referee"], stopped["counts"], stopped["gates"]) == (None, None, None)
    assert stopped["verification"]["rules"] == [] and stopped["sentences"] == []
    assert stopped["attempts"][0]["attempts"][0]["answer"] == '{"status": "missing"}'


def test_results_are_not_replaced_without_force(tmp_path: Path) -> None:
    out = tmp_path / "deeper" / "out"
    first = counts_readout(counts_of((24310, 1021), (24150, 1111)))
    second = dataclasses.replace(first, analyst_iv_version="9.9.9")
    holds = re.escape(f"{out} already holds results; use --force")

    assert write_outputs(first, out) == OUTPUT_NAMES == ("readout.md", "readout.json")
    (out / "notes.txt").write_text("mine", encoding="utf-8")
    before = {path.name: path.read_bytes() for path in out.iterdir()}
    with pytest.raises(FileExistsError, match=holds):
        write_outputs(second, out)
    assert {path.name: path.read_bytes() for path in out.iterdir()} == before  # nothing touched

    for name in OUTPUT_NAMES:  # either file alone is a result
        (tmp_path / name).mkdir()
        (tmp_path / name / name).write_text("x", encoding="utf-8")
        with pytest.raises(FileExistsError):
            write_outputs(second, tmp_path / name)

    assert write_outputs(second, out, force=True) == OUTPUT_NAMES
    assert "9.9.9" in (out / "readout.json").read_text(encoding="utf-8")
    assert "9.9.9" in (out / "readout.md").read_text(encoding="utf-8")
    assert (out / "notes.txt").read_text(encoding="utf-8") == "mine"  # nothing else is touched


def broken_json(readout: Readout) -> Readout:
    """A readout whose JSON cannot be made: a NaN is not JSON (a bug in the pipeline, no input)."""
    assert readout.counts is not None
    broken = dataclasses.replace(readout.counts.difference, z_statistic=float("nan"))
    return dataclasses.replace(
        readout, counts=dataclasses.replace(readout.counts, difference=broken)
    )


@pytest.mark.parametrize("stale", [False, True], ids=["new-folder", "old-results-and-force"])
@pytest.mark.parametrize("fails", ["rendering", "second-write", "second-rename"])
def test_a_report_that_cannot_be_made_or_written_leaves_no_temporary_file_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fails: str, stale: bool
) -> None:
    good = counts_readout(counts_of((24310, 1021), (24150, 1111)))
    out = tmp_path / "out"
    if stale:
        write_outputs(good, out)
    before = {p.name: p.read_bytes() for p in out.iterdir()} if stale else None
    readout = dataclasses.replace(good, analyst_iv_version="9.9.9")
    if fails == "rendering":
        readout = broken_json(readout)
    elif fails == "second-write":  # the disk fills up after the first of the two files
        written, real = [], Path.write_text

        def write_text(self: Path, *args: Any, **kwargs: Any) -> int:
            written.append(self.name)
            if len(written) == 2:
                raise OSError(28, "No space left on device")
            return real(self, *args, **kwargs)

        monkeypatch.setattr(Path, "write_text", write_text)
    else:  # something stands where readout.json goes, after readout.md was put in place
        renamed, replace = [], os.replace

        def failing_replace(source: Any, target: Any) -> None:
            renamed.append(target)
            if len(renamed) == 2:
                raise OSError(21, "Is a directory", str(target))
            replace(source, target)

        monkeypatch.setattr(os, "replace", failing_replace)

    with pytest.raises((ValueError, OSError)):
        write_outputs(readout, out, force=stale)

    left = {p.name: p.read_bytes() for p in out.iterdir()} if out.exists() else None
    if fails == "second-rename":  # no rollback: the first file is in place, and no temporary one
        assert left is not None and "9.9.9" in left["readout.md"].decode()
        assert set(left) == ({"readout.md", "readout.json"} if stale else {"readout.md"})
        if stale and before is not None:
            assert left["readout.json"] == before["readout.json"]  # the old one, beside the new
    elif stale:
        assert left == before  # the old results are whole, and no temporary file is left
    elif fails == "rendering":
        assert left is None  # not even the folder
    else:
        assert left == {}  # the folder was made, and nothing half written is in it
