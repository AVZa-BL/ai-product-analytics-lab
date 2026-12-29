import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F2/tools")
import secpatch as sp
from pathlib import Path

S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"
T16, T17 = S + "T16.md", S + "T17.md"

# ---- T16: tests/schemas.py is never written; test_draft.py does not call it
text = Path(T16).read_text(encoding="utf-8")
_, _, body = sp.block_span(text, "tests/test_draft.py")
assert body == sp.orig_text("tests/test_draft.py"), "the block of T16 is not the file as it was"
sp.cut_block(T16, "tests/test_draft.py",
    "from tests.case_data import file_set\nfrom tests.schemas import assert_api_schema\n",
    "from tests.case_data import file_set\n")
sp.cut_block(T16, "tests/test_draft.py",
    "def test_the_schema_of_the_case_types_fourteen_fields_inside_the_api_subset() -> None:\n"
    "    schema = draft_schema(CLOSED)\n\n    assert_api_schema(schema)\n",
    "def test_the_schema_of_the_case_types_fourteen_fields() -> None:\n    schema = draft_schema(CLOSED)\n\n")

# the paragraph and the block of schemas.py
text = Path(T16).read_text(encoding="utf-8")
para_start = text.index("`schemas.py` is slice 1's own checker of the API's subset, kept whole")
para_end = text.index("\n\n", para_start) + 2
assert text[para_end:].startswith("<!-- file: analyst-iv-diagnose/tests/schemas.py -->")
Path(T16).write_text(text[:para_start] + text[para_end:], encoding="utf-8")
sp.drop_block(T16, "tests/schemas.py")

sp.replace_text(T16,
    "so the schema is run through the checker of the API's subset and every enum is typed again by hand.",
    "so every enum is typed again by hand, and only the first call of the live run (T38) shows that the API takes the schema.")
sp.replace_text(T16,
    "`analyst-iv-diagnose/tests/test_draft.py`, `analyst-iv-diagnose/tests/schemas.py`\n",
    "`analyst-iv-diagnose/tests/test_draft.py`\n")
sp.replace_text(T16,
    "- Derived from slice 1's plan tree, each quoted whole with its origin in its first lines: `tests/schemas.py` is slice 1's `tests/schemas.py` kept whole (the checker of the subset of JSON Schema that the API accepts, which every schema that a task sends passes in its own test); `draft.py` keeps",
    "- Derived from slice 1's plan tree, quoted whole with its origin in its first lines: `draft.py` keeps")
sp.replace_text(T16,
    "| `test_the_schema_of_the_case_types_fourteen_fields_inside_the_api_subset` | The schema of the case passes the checker of the API's subset (`assert_api_schema`), is 3,104 bytes as JSON,",
    "| `test_the_schema_of_the_case_types_fourteen_fields` | The schema of the case is 3,104 bytes as JSON,")
sp.replace_text(T16,
    "| A schema that the API would refuse; a field missing, renamed,",
    "| A field missing, renamed,")
sp.replace_text(T16,
    "ruff check src/analyst_iv_diagnose/draft.py tests/test_draft.py tests/schemas.py\n",
    "ruff check src/analyst_iv_diagnose/draft.py tests/test_draft.py\n")
sp.replace_text(T16,
    "analyst-iv-diagnose/tests/test_draft.py analyst-iv-diagnose/tests/schemas.py &&\n",
    "analyst-iv-diagnose/tests/test_draft.py &&\n")
sp.replace_text(T16,
    "The schema is checked against the checker of the API's subset that `tests/schemas.py` keeps, and every answer in the tests is written by hand; the checker has no test of its own in this project, and one changed to refuse nothing leaves the tests of this task passing; the first call of a model is the live run of T38.\n",
    "Every answer in the tests is written by hand, and no test holds the API's rules for a schema (no length, count, number, null or repeated member): the first call of a model is the live run of T38.\n"
    "- That the provider accepts both closed schemas (the draft schema of this task and the premise schema of T17) is checked only by the first call of T38.\n")

# ---- T17: test_premise.py does not call it
sp.swap_to_sandbox(T17, "tests/test_premise.py")
sp.replace_text(T17,
    "; from T16, `tests/schemas.py` (`assert_api_schema`, the checker of the API's subset of JSON Schema). Through them",
    ". Through them")
sp.replace_text(T17,
    "| `test_the_schema_is_five_required_strings_inside_the_api_subset` | `PREMISE_SCHEMA` passes the checker of the API's subset and is an object of five required string properties,",
    "| `test_the_schema_is_five_required_strings` | `PREMISE_SCHEMA` is an object of five required string properties,")
sp.replace_text(T17,
    "| A schema that the API refuses, which no offline test of a model call can see; a field missing,",
    "| A field missing,")
sp.replace_text(T17,
    "or that the API accepts the schema. The schema is checked against `tests/schemas.py` (slice 1's checker of the API's subset, kept whole), and every answer in the tests is typed by hand; the first call of a model is the live run of T38.",
    "or that the API accepts the schema (the draft schema of T16 and this one are accepted or refused together by the first call of T38 and by no test before it). Every answer in the tests is typed by hand; the first call of a model is the live run of T38.")
