"""Every form of every refusal list is refused in the context its row names.

The forms are data copied from the contract (tests/data/forms/*.json), never read from the lists
of the code, so a form dropped from a list, or a list that stops being searched, fails here. A
file holds the `frames` (the typed fields and cites of a sentence, by class) and the `forms`:
a class, the form and the sentence it stands in (`{form}` is the form, `{Form}` the same with a
capital for the start of a sentence; a frame may hold the `context` that its forms share). Each
sentence is typed as the rules' rows are, built on the fixture its frame names and run through the
check of the words and the check of the reasons and actions; it is met when a problem begins with
the frame's phrase. A later task adds a file and no test.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from analyst_iv_diagnose.verify_claims import check_claims
from analyst_iv_diagnose.verify_reasons import check_reasons
from tests.rules_harness import fixture, refusal, typed

FORMS = Path(__file__).parent / "data" / "forms"
_PLAIN = {
    "ok": False,
    "event": "none",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": None,
    "fixture": "case",
    "others": None,
    "prior": [],
}


def load_forms() -> dict[str, dict[str, Any]]:
    """Every form of every file as the row that types its sentence, by `class:form`."""
    found: dict[str, dict[str, Any]] = {}
    for path in sorted(FORMS.glob("*.json")):
        data = json.loads(path.read_text())
        for record in data["forms"]:
            form = record["form"]
            capital = form[:1].upper() + form[1:]
            frame = dict(data["frames"][record["class"]])
            context = record.get("context") or frame.pop("context")
            text = context.replace("{form}", form).replace("{Form}", capital)
            found[f"{record['class']}:{form}"] = {
                **_PLAIN,
                **frame,
                "id": record["class"],
                "text": text,
            }
    return found


ROWS = load_forms()


@pytest.mark.parametrize("name", ROWS)
def test_a_listed_form_is_refused_in_its_context(name: str) -> None:
    row = ROWS[name]
    fx = fixture(row["fixture"])
    report = typed(row)
    problems = [
        problem
        for check in (check_claims, check_reasons)
        for problem in check(report, fx.ledger, fx.closed, fx.gates)
        if problem.where == report.sentences[-1].id
    ]

    assert refusal(row, problems) is None
