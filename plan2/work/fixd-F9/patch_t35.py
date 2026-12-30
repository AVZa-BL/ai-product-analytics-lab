import importlib.util
import pathlib
import re
import sys

P = pathlib.Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
spec = importlib.util.spec_from_file_location("embed", P / "tools/embed.py")
embed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(embed)

GATES = "analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py"
TESTS = "analyst-iv-diagnose/tests/test_gate_states.py"

PARA_TESTS = (
    "One more test file of an earlier task changes, because the onset that no day qualifies for (`none`) "
    "no longer reads like the onset that is not located. `tests/test_gate_states.py` of T28 pinned "
    "`the onset is not located` for both, in condition 4 and in the state of the gate; the contract gives "
    "those words to `not_located` only (4.3, 9.4), so its row `no-onset` now expects `no onset was found: "
    "the series does not move in the headline's direction on any day of the pair` and the row of the onset "
    "that is not located keeps the contract's words. One test is added: line 4 of the gate lines of ev1 and "
    "ev4 of the case, the two events on the Android series, which never fell. The file holds 30 tests of 82 "
    "rows and is quoted whole."
)
SENT_GATES = (
    " An onset that is `none` (no day of the pair qualifies) reads `no onset was found: the series does not "
    "move in the headline's direction on any day of the pair` in condition 4 and in the state of the gate, "
    "and `not_located` keeps the contract's `the onset is not located`; both close the gate at condition 4, "
    "and the blocker `onset_not_located`, whose clearing input moves the windows, is raised only for "
    "`not_located`."
)
LIMIT = (
    "- The words for an onset that is `none` are the plan's: the contract gives words to `not_located` only. "
    "They say that the series does not move in the headline's direction on any day of the pair, which is "
    "what `none` means when no day qualifies; the rule also returns `none` when a day of the 42 it needs is "
    "missing from the series, and the line then says the same. A series with a missing day is not in the "
    "case's files and is not tested."
)


def common(text: str) -> str:
    """The prose edits, the same in the template and in the section."""
    def once(old: str, new: str, t: str) -> str:
        assert t.count(old) == 1, old
        return t.replace(old, new)

    lines = text.split("\n")
    out = []
    for line in lines:
        if line.startswith("- Modify: "):
            line += ", `analyst-iv-diagnose/tests/test_gate_states.py`"
        elif line.startswith("The fit of `rate_moves_with_movement` is read in three ways"):
            line += SENT_GATES
        elif line == "- The changes of Step 5 are hand-made and not exhaustive.":
            out.append(LIMIT)
        out.append(line)
    text = "\n".join(out)
    text = once(
        "python -m pytest tests/test_gate_states_retention.py tests/test_report_sections.py -q",
        "python -m pytest tests/test_gate_states_retention.py tests/test_report_sections.py tests/test_gate_states.py -q",
        text,
    )
    text = once(
        "tests/test_gate_seeds.py tests/test_report_sections.py",
        "tests/test_gate_seeds.py tests/test_report_sections.py tests/test_gate_states.py",
        text,
    ) if "ruff check src/analyst_iv_diagnose/hypotheses.py" in text else text
    text = once(
        "to the rounding and the sign of the points in the words of a fit and to the entries that the total of the case is read from.",
        "to the rounding and the sign of the points in the words of a fit, to the entries that the total of the case is read from and to the "
        "words of condition 4 for an onset that is `none` and for one that is not located, with the blocker that only the second raises.",
        text,
    )
    text = once(
        "analyst-iv-diagnose/tests/test_report_sections.py &&\n  git commit",
        "analyst-iv-diagnose/tests/test_report_sections.py analyst-iv-diagnose/tests/test_gate_states.py &&\n  git commit",
        text,
    )
    return text


def patch_tpl(text: str) -> str:
    text = common(text)
    marker = "@@FILE analyst-iv-diagnose/tests/test_report_sections.py@@\n"
    assert text.count(marker) == 1
    return text.replace(marker, marker + "\n" + PARA_TESTS + f"\n\n@@FILE {TESTS}@@\n")


def once_md(old: str, new: str, t: str) -> str:
    assert t.count(old) == 1, old
    return t.replace(old, new)


def patch_md(text: str) -> str:
    text = common(text)
    text = once_md("**37 hand-made changes**", "**43 hand-made changes**", text)
    # the gates.py block: replace the fenced body with the sandbox file
    head = f"<!-- file: {GATES} -->\n"
    assert text.count(head) == 1
    i = text.index(head)
    old_block_end = text.index("\n```\n", i + len(head)) + len("\n```")
    # the block is a fence of three backticks (checked), ends at the first closing fence line
    assert text[i + len(head):].startswith("```python\n")
    new_block = embed.do_file(GATES)
    text = text[:i] + new_block + text[old_block_end:]
    # the new test file block, after the block of test_report_sections.py
    head = "<!-- file: analyst-iv-diagnose/tests/test_report_sections.py -->\n"
    assert text.count(head) == 1
    j = text.index(head)
    end = text.index("\n```\n", j + len(head)) + len("\n```")
    return text[:end] + "\n\n" + PARA_TESTS + "\n\n" + embed.do_file(TESTS) + text[end:]


sec = P / "sections"
for name, fn in (("T35.tpl.md", patch_tpl), ("T35.md", patch_md)):
    path = sec / name
    new = fn(path.read_text(encoding="utf-8"))
    (P / "work/fixd-F9" / (name + ".new")).write_text(new, encoding="utf-8")
print("written to work/fixd-F9/*.new; nothing moved yet")
