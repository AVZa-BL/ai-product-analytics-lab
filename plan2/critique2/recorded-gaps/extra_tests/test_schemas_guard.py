import pytest
from tests.schemas import api_schema_problems, assert_api_schema

OK = {"type": "object", "properties": {"a": {"type": "string", "enum": ["x"]}, "b": {"type": "array", "items": {"type": "integer"}}},
      "required": ["a", "b"], "additionalProperties": False}

def with_a(**kw):
    return {**OK, "properties": {**OK["properties"], "a": kw}}

def nested(bad):  # a bad schema one level below the top: object -> array -> object
    return {"type": "object", "properties": {"l": {"type": "array", "items": bad}}, "required": ["l"], "additionalProperties": False}

LEAF = {"type": "object", "properties": {"v": {"type": "string"}}, "required": ["v"], "additionalProperties": False}

@pytest.mark.parametrize("schema, word", [
    ({**OK, "minItems": 1}, "keyword"),
    (with_a(type="null"), "type must be"),
    (with_a(type="string", enum=[1]), "enum lists strings"),
    ({k: v for k, v in OK.items() if k != "additionalProperties"}, "additionalProperties"),
    ({**OK, "required": ["a"]}, "every property must be required"),
    ({**OK, "properties": {**OK["properties"], "reasoning": {"type": "string"}}, "required": ["a", "b", "reasoning"]}, "must not be named"),
    (nested({**LEAF, "pattern": "x"}), "keyword"),
    (nested({**LEAF, "additionalProperties": True}), "additionalProperties"),
], ids=["keyword","null-type","enum-nonstring","open-object","optional-property","forbidden-name","bad-in-array-items","bad-nested-object"])
def test_checker_refuses(schema, word):
    problems = api_schema_problems(schema)
    assert problems and word in " ".join(problems)

def test_checker_accepts_a_schema_inside_the_subset():
    assert api_schema_problems(OK) == []

def test_assert_api_schema_fails_on_a_problem_and_passes_inside_the_subset():
    assert_api_schema(OK)
    with pytest.raises(AssertionError):
        assert_api_schema({**OK, "minItems": 1})
