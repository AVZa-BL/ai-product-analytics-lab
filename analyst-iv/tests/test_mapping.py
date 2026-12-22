import json

import pytest

from analyst_iv.documents import Document
from analyst_iv.mapping import map_spec, set_path
from analyst_iv.proposers import ReplayProposer

BRIEF = Document(name="brief.md", text=(
    "Offer page test. We split players 50/50 between control and variant_b. "
    "Primary metric revenue_usd_7d, baseline 1.9 with standard deviation 10.0. "
    "We want to detect a 50% relative lift with alpha 0.05 and power 0.80 over 21 days."
))


def claim(path, value, quote, kind="document", doc="brief.md", note=""):
    return {
        "path": path, "value": value, "kind": kind, "document": doc, "quote": quote, "note": note,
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
    replay = ReplayProposer({"mapping": [
        {"claims": [bad_claim], "open_questions": []},
        {"claims": [bad_claim], "open_questions": []},
        {"claims": [bad_claim], "open_questions": []},
    ]})
    result = map_spec([BRIEF], replay, repairs=2)
    assert result.status == "needs_answers"
    assert any(expected in q for q in result.questions)


@pytest.mark.parametrize(("length", "accepted"), [(500, True), (501, False)])
def test_a_verbatim_quote_is_accepted_up_to_500_characters(length, accepted):
    long = Document(name="long.md", text="alpha 0.05 " * 50)
    quoted = claim("design.alpha", 0.05, long.text[:length], doc="long.md")
    result = map_spec([long], ReplayProposer({"mapping": [_answer(quoted)]}), repairs=0)
    assert bool(result.rows) == accepted
    assert any("at most 500" in q for q in result.questions) != accepted


_SALT = "hybrid_offer_page_2026_10_results"
_SALTED = f"The salt is {_SALT}."
_NOT_DRAFT = "The alpha is not 0.1 as first drafted; it stays 0.05."
_TOLERANCE = "The guardrail tolerance is 10% relative."


@pytest.mark.parametrize(
    ("text", "path", "value", "quote", "verified"),
    [
        # Approximate or negated wording around the quote in the document, not only inside it.
        ("The test will run for about 21 days in total.", "design.planned_duration_days", 21,
         "21 days in total", False),
        (_NOT_DRAFT, "design.alpha", 0.1, "0.1 as first drafted", False),
        (_NOT_DRAFT, "design.alpha", 0.05, "it stays 0.05", True),
        (_NOT_DRAFT, "design.alpha", 0.05, "0.1 as first drafted", False),  # near, not in it
        ("The test runs 21 days in total. " + "Nothing else is planned. " * 4
         + "Earlier: about 21 days in total.", "design.planned_duration_days", 21,
         "21 days in total", False),  # every place the quote appears is checked
        ("Alpha 0.05. " * 21, "design.alpha", 0.05, "Alpha 0.05.", False),  # over 20 places
        # Text: case-sensitive, on word boundaries, judged against the document's own text.
        (_SALTED, "procedure.bucketing_salt", _SALT, f"salt is {_SALT}", True),
        (_SALTED, "procedure.bucketing_salt", "hybrid_offer", f"salt is {_SALT}", False),
        (_SALTED, "procedure.bucketing_salt", _SALT.upper(), f"salt is {_SALT}", False),
        (_SALTED, "procedure.bucketing_salt", _SALT.upper(), f"SALT IS {_SALT.upper()}", False),
        (_SALTED, "procedure.bucketing_salt", _SALT[7:], _SALT[7:], False),
        (f"Owner a. {_SALTED}", "owner", "a", f"salt is {_SALT}", False),
        # "İ" lower-cases to two characters; the checked text must not shift.
        ("İ" * 10 + " salt is x1. Owner is a.", "owner", "Owner", "salt is x1.", False),
        ("Owner İstanbul team here", "owner", "Owner", "Owner i\u0307stanbul", False),
        # Numbers: verify's grammar; a percent gives only the /100 reading.
        ("The relative MDE is 2,5% of baseline.", "design.mde_relative", 0.25,
         "relative MDE is 2,5%", False),
        (_TOLERANCE, "guardrails[0].tolerance_relative", 10, "tolerance is 10% relative", False),
        (_TOLERANCE, "guardrails[0].tolerance_relative", 0.1, "tolerance is 10% relative", True),
    ],
)
def test_a_document_claim_verifies_only_as_written(text, path, value, quote, verified):
    doc = Document(name="d.md", text=text)
    answer = _answer(claim(path, value, quote, doc="d.md"))
    result = map_spec([doc], ReplayProposer({"mapping": [answer]}), repairs=0)
    assert [row["value"] for row in result.rows] == ([value] if verified else [])


def test_missing_and_image_claims_become_questions_and_are_never_used():
    chart = Document(name="chart.png", text="", image=b"x", media_type="image/png")
    replay = ReplayProposer({"mapping": [{
        "claims": [
            claim("design.planned_duration_days", None, "", kind="missing", note="no duration"),
            claim("design.power", 0.8, "", kind="image", doc="chart.png"),
        ],
        "open_questions": [],
    }]})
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


def _answer(*claims, open_questions=()):
    return {"claims": list(claims), "open_questions": list(open_questions)}


_ALPHA = "alpha 0.05"
_BAD_ANSWERS = [
    {"claims": "abc", "open_questions": []},
    {"claims": [1], "open_questions": []},
    _answer({"path": "design.alpha", "value": 0.05, "document": "brief.md", "quote": _ALPHA,
             "note": ""}),  # no kind
    _answer(claim("..", 1, "", kind="inferred")),
    _answer(claim("", 1, "", kind="inferred")),
    _answer(claim("a", 1, "", kind="inferred"), claim("a.b", 2, "", kind="inferred")),
    _answer(claim("arms[99999999].name", "x", "", kind="inferred")),
    _answer(claim("design.alpha", 0.05, "", kind="bogus")),
    _answer(claim("primary_metric.name", "INVENTED_METRIC", "baseline 1.9 with standard")),
    _answer(claim("design.alpha", True, "We want to detect alpha 0.05 and power")),
    _answer(claim("design.alpha", "0.9", "We want to detect alpha 0.05 and power")),
    _answer(claim("design.alpha", 0.05, "alpha 0.05 and power"),
            claim("design.alpha", 0.01, "alpha 0.05 and power")),
    {"claims": [], "open_questions": "abc"},
]


@pytest.mark.parametrize("answer", _BAD_ANSWERS)
def test_malformed_model_output_ends_as_needs_answers_without_raising(answer):
    result = map_spec([BRIEF], ReplayProposer({"mapping": [answer]}), repairs=0)
    assert result.status == "needs_answers" and result.spec_text is None
    assert result.questions
    assert all(row["path"] != "design.alpha" or row["value"] == 0.05 for row in result.rows)


_RAW_BAD_ANSWERS = [
    "[" * 100000 + "]" * 100000,
    '{"claims": ' + '{"a":' * 100000 + "1" + "}" * 100000 + "}",
    '{"claims": [], "open_questions": [], "x": ' + "9" * 5000 + "}",
    json.dumps(_answer(claim("design.alpha", 10**400, "alpha 0.05 and power"))),
    '{"claims": [{"path": "design.alpha", "value": NaN, "kind": "inferred", "document": "",'
    ' "quote": "", "note": ""}], "open_questions": []}',
    '{"claims": [{"path": "design.alpha", "value": Infinity, "kind": "inferred", "document": "",'
    ' "quote": "", "note": ""}], "open_questions": []}',
    json.dumps(_answer(claim("design.alpha", 1e16, "", kind="inferred"))),
    json.dumps(_answer(claim("id", "   ", "", kind="inferred"))),
    json.dumps(_answer(claim("id", "x" * 501, "", kind="inferred"))),
    json.dumps(_answer(*[claim(f"f{i}", i, "", kind="inferred") for i in range(201)])),
    *(
        json.dumps(_answer(claim(path, 1, "", kind="inferred")))
        for path in (
            "a[" + "9" * 5000 + "]",
            "a[" + "\u0663" * 5000 + "]",
            ".".join(["a"] * 1000),
            "a" + "[0]" * 1000,
            "a" * 201,
            ".".join(["a"] * 21),
            "arms[01].name",  # one spelling per field: no leading zeros
        )
    ),
]


@pytest.mark.parametrize("raw", _RAW_BAD_ANSWERS)
def test_hostile_model_output_ends_as_needs_answers_without_raising(raw):
    result = map_spec([BRIEF], ReplayProposer({"mapping": [raw]}), repairs=0)
    assert result.status == "needs_answers" and result.spec_text is None
    assert result.questions and not result.rows


# The first path uses a node as a mapping and the second as a list, or the reverse.
_KIND_CONFLICTS = [
    ("a.b", "a[1]"),
    ("a.b", "a[0]"),
    ("a.b", "a[0][0]"),
    ("a[0].b", "a[0][1]"),
    ("a[0]", "a.b.c"),
]


@pytest.mark.parametrize(("first", "second"), _KIND_CONFLICTS)
def test_set_path_refuses_a_node_of_the_other_kind(first, second):
    root = {}
    set_path(root, first, 1)
    with pytest.raises(ValueError):
        set_path(root, second, 2)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (claim("a.b", 2, "", kind="inferred"), claim("a", 1, "", kind="inferred")),
        (claim("a[0]", 1, "", kind="inferred"), claim("a[0].x", 2, "", kind="inferred")),
        (claim("a[0].x", 2, "", kind="inferred"), claim("a[0]", 1, "", kind="inferred")),
        (claim("a.b", 1, "", kind="inferred"), claim("a.b", 2, "", kind="inferred")),
        *(
            (claim(f, 1, "", kind="inferred"), claim(s, 2, "", kind="inferred"))
            for f, s in _KIND_CONFLICTS
        ),
    ],
)
def test_colliding_claims_keep_the_first_and_ask(first, second):
    result = map_spec(
        [BRIEF], ReplayProposer({"mapping": [_answer(first, second)]}), repairs=0
    )
    assert [r["path"] for r in result.rows] == [first["path"]]
    assert any("conflicts" in q for q in result.questions)


def test_open_questions_with_a_non_string_item_is_a_question():
    result = map_spec(
        [BRIEF], ReplayProposer({"mapping": [_answer(open_questions=[1])]}), repairs=0
    )
    assert any("open_questions" in q for q in result.questions)
