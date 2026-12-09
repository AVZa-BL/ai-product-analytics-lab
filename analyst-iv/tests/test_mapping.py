import json

import pytest

from analyst_iv.documents import Document
from analyst_iv.mapping import map_spec, set_path
from analyst_iv.proposers import ReplayProposer

BRIEF = Document(
    name="brief.md",
    text=(
        "Offer page test. We split players 50/50 between control and variant_b. "
        "Primary metric revenue_usd_7d, baseline 1.9 with standard deviation 10.0. "
        "We want to detect a 50% relative lift with alpha 0.05 and power 0.80 over 21 days."
    ),
)


def claim(path, value, quote, kind="document", doc="brief.md", note=""):
    return {
        "path": path,
        "value": value,
        "kind": kind,
        "document": doc,
        "quote": quote,
        "note": note,
    }


def test_set_path_builds_nested_dicts_and_lists():
    root = {}
    set_path(root, "arms[1].name", "variant_b")
    set_path(root, "arms[0].name", "control")
    set_path(root, "design.alpha", 0.05)
    assert root == {"arms": [{"name": "control"}, {"name": "variant_b"}], "design": {"alpha": 0.05}}


@pytest.mark.parametrize(
    ("bad_claim", "expected"),
    [
        (claim("design.alpha", 0.05, "alpha is five percent"), "not found in"),  # quote absent
        (claim("design.power", 0.9, "power 0.80"), "number"),  # value not in quote
        (
            claim("design.mde_relative", 0.5, "detect a 50% relative lift", doc="nope.md"),
            "no document",
        ),
    ],
)
def test_unsupported_claims_are_sent_back_then_become_questions(bad_claim, expected):
    replay = ReplayProposer(
        {
            "mapping": [
                {"claims": [bad_claim], "open_questions": []},
                {"claims": [bad_claim], "open_questions": []},
                {"claims": [bad_claim], "open_questions": []},
            ]
        }
    )
    result = map_spec([BRIEF], replay, repairs=2)
    assert result.status == "needs_answers"
    assert any(expected in q for q in result.questions)


def test_a_claim_without_its_fields_is_a_question_not_a_crash():
    replay = ReplayProposer(
        {
            "mapping": [
                {
                    "claims": [{"path": "design.alpha", "kind": "inferred", "value": 0.05}],
                    "open_questions": [],
                }
            ]
        }
    )
    result = map_spec([BRIEF], replay, repairs=0)
    assert result.status == "needs_answers"
    assert any("required JSON" in q for q in result.questions)


@pytest.mark.parametrize("paths", [["[0].x"], ["design", "design.alpha"]])
def test_an_unusable_path_is_a_question_not_a_crash(paths):
    claims = [claim(p, 1, "", kind="inferred") for p in paths]
    replay = ReplayProposer({"mapping": [{"claims": claims, "open_questions": []}]})
    result = map_spec([BRIEF], replay, repairs=0)
    assert any("not a usable spec path" in q for q in result.questions)


def test_missing_and_image_claims_become_questions_and_are_never_used():
    chart = Document(name="chart.png", text="", image=b"x", media_type="image/png")
    replay = ReplayProposer(
        {
            "mapping": [
                {
                    "claims": [
                        claim(
                            "design.planned_duration_days",
                            None,
                            "",
                            kind="missing",
                            note="no duration given",
                        ),
                        claim("design.power", 0.8, "", kind="image", doc="chart.png"),
                    ],
                    "open_questions": [],
                }
            ]
        }
    )
    result = map_spec([BRIEF, chart], replay, repairs=0)
    assert result.status == "needs_answers" and result.spec_text is None
    assert any("planned_duration_days" in q for q in result.questions)
    assert any("chart.png" in q and "power" in q for q in result.questions)


def test_a_complete_mapping_builds_a_spec_referee_accepts(spec_path):
    # A real, valid spec expressed as 'inferred' claims, to prove the YAML builds and validates.
    import yaml

    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    claims = []

    def walk(prefix, node):
        if isinstance(node, dict):
            for key, child in node.items():
                walk(f"{prefix}.{key}" if prefix else str(key), child)
        elif isinstance(node, list):
            for i, child in enumerate(node):
                walk(f"{prefix}[{i}]", child)
        else:
            claims.append(claim(prefix, node, "", kind="inferred", note="test"))

    walk("", spec)
    replay = ReplayProposer({"mapping": [json.dumps({"claims": claims, "open_questions": []})]})
    result = map_spec([BRIEF], replay, repairs=0)
    assert result.status == "ok" and "referee_spec_version" in result.spec_text
    assert {row["kind"] for row in result.rows} == {"inferred"}
