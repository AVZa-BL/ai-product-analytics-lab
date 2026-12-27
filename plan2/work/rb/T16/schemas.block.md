<!-- file: analyst-iv-diagnose/tests/schemas.py -->
```python
# Origin: slice 1's tests/schemas.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept whole.
"""The subset of JSON Schema the API accepts for a structured answer, as one checker.

Every schema that a task sends to the model passes `assert_api_schema` in its own test. A schema
outside the subset is a 400 from the API, and the mocked transport that the tests use cannot show
that, so what is known about the subset is checked here, in one place that the tasks share.
"""

from typing import Any

# Only these keywords are used. `anyOf`, `oneOf`, `allOf`, `$ref`, `pattern`, the length and the
# range keywords are outside the subset, so a closed list is the shortest way to refuse them all.
KEYWORDS = ("type", "properties", "required", "items", "enum", "additionalProperties")
TYPES = ("object", "array", "string", "integer", "number", "boolean")
# A property with one of these names can make the API refuse the answer ("reasoning_extraction").
FORBIDDEN_NAMES = ("reasoning", "thinking", "trace")


def api_schema_problems(schema: Any, where: str = "schema") -> list[str]:
    """Every way in which the schema leaves the subset; empty when it is inside it."""
    problems = [
        f"{where}: the keyword {key!r} is outside the subset the API accepts"
        for key in schema
        if key not in KEYWORDS
    ]
    kind = schema.get("type")
    if kind not in TYPES:  # a list of types (a union) and "null" land here
        problems.append(f"{where}: type must be one of {TYPES}, no union and no null: {kind!r}")
    enum = schema.get("enum")
    if enum is not None and not all(isinstance(member, str) for member in enum):
        problems.append(f"{where}: an enum lists strings; write a missing value as 'none'")
    if kind == "object":
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is not False:
            problems.append(f"{where}: an object must say additionalProperties: false")
        if sorted(schema.get("required", [])) != sorted(properties):
            problems.append(f"{where}: every property must be required, no optional one")
        for name, sub_schema in properties.items():
            if name in FORBIDDEN_NAMES:
                problems.append(f"{where}.{name}: a property must not be named {name!r}")
            problems += api_schema_problems(sub_schema, f"{where}.{name}")
    elif kind == "array":
        problems += api_schema_problems(schema.get("items"), f"{where}[]")
    return problems


def assert_api_schema(schema: Any) -> None:
    """Fail, listing every problem, unless the schema is inside the subset the API accepts."""
    problems = api_schema_problems(schema)
    assert not problems, "the API would refuse or mistrust this schema:\n" + "\n".join(problems)
```
