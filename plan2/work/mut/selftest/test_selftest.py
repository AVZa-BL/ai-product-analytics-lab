"""Self-test of mutate_run.py: a golden test of the mutant generator, and the tool run on two toy
projects: toy/ (src/toypkg, tests/), whose mutants were designed to end in every status, and
toy_slow/ (src/slowpkg), whose tests pay a one-time cost the way the real suite pays for its case data.

Run (from the folder above this one, with the sandbox's python, so nothing is written to disk
outside the folder selftest/_runs):

    PYTHONDONTWRITEBYTECODE=1 <sandbox>/.venv/bin/python -m pytest -p no:cacheprovider -q \
        selftest/test_selftest.py
"""

import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mutate_run  # noqa: E402

TOOL = HERE.parent / "mutate_run.py"
TOY = HERE / "toy"
SLOW = HERE / "toy_slow"
FLAKY = HERE / "toy_flaky"
RUNS = HERE / "_runs"
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}

# Every mutant of the toy and the status the FIRST run (the selected tests only) gives it.
EXPECTED = {
    # add(): an exact assertion kills both. test_late.py also runs add() at import, and a mutant
    # makes it uncollectable (exit 2): the run is repeated without that file and test_add kills
    "toypkg/calc.py:5:13:arith:Add->Sub": "killed",
    "toypkg/calc.py:5:11:return:return-None": "killed",
    # is_adult(): the test never tries 18, so the boundary mutants survive (a test gap)
    "toypkg/calc.py:9:15:cmp:GtE->Gt": "survived",
    "toypkg/calc.py:9:18:int:18->19": "survived",
    "toypkg/calc.py:9:11:return:return-None": "killed",
    # scale(): x * 1 -> x / 1 gives 5.0 == 5, an equivalent mutant; the other two are killed
    "toypkg/calc.py:13:13:arith:Mult->Div": "survived",
    "toypkg/calc.py:13:15:int:1->0": "killed",
    "toypkg/calc.py:13:11:return:return-None": "killed",
    # remember(): dropping the call is seen
    "toypkg/calc.py:17:4:call:pass": "killed",
    # recall(): its only test fails alone (it needs test_remember first), so it is left out and
    # nothing is left to judge: unjudged, an error. --confirm runs the whole suite in its order
    "toypkg/calc.py:21:11:return:return-None": "error",
    "toypkg/calc.py:21:17:int:1->0": "error",
    # countdown(): `while True` never ends; the `n -= 1` line has a pragma and no mutant
    "toypkg/spin.py:2:10:cond:while-True": "timeout",
    "toypkg/spin.py:2:10:cond:while-False": "killed",
    "toypkg/spin.py:2:12:cmp:Gt->GtE": "killed",
    "toypkg/spin.py:2:14:int:0->1": "killed",
    "toypkg/spin.py:4:11:return:return-None": "killed",
    # derived(): only a fixture (test_consumer.py) runs it and the one test that uses the value
    # only compares it, so no selected test notices; the whole suite does (--confirm)
    "toypkg/spin.py:8:11:int:30->31": "survived",
    "toypkg/spin.py:8:11:return:return-None": "survived",
    "toypkg/spin.py:8:14:arith:Add->Sub": "survived",
    "toypkg/spin.py:8:16:int:1->0": "survived",
    # state.py: test_b fails alone (STATE is empty until test_a has run). INIT = 6: test_a passes,
    # test_b is left out: unjudged, not a survivor. push() dropped: only test_a is selected and it
    # asserts nothing: a survivor of the selected tests that test_b kills in the whole suite.
    # top(): its only test is left out. STATE[-0] is STATE[0]: equivalent, even for the whole suite
    "toypkg/state.py:1:7:int:5->6": "error",
    "toypkg/state.py:6:4:call:pass": "survived",
    "toypkg/state.py:10:11:return:return-None": "error",
    "toypkg/state.py:10:18:int:1->0": "error",
    # boot.py: `[1] / 3` breaks the import of the test module (collection error: an error)
    "toypkg/boot.py:1:11:arith:Mult->Div": "error",
    "toypkg/boot.py:1:8:int:1->0": "killed",
    "toypkg/boot.py:1:13:int:3->4": "killed",
    "toypkg/boot.py:5:11:return:return-None": "killed",
    "toypkg/boot.py:5:16:arith:Mult->Div": "killed",
    # label(): only test_late.py runs it, at import and in a test; without that file (it cannot be
    # imported under the mutant) every other selected test passes: noticed by an import error only
    "toypkg/calc.py:25:11:return:return-None": "error",
    # LIMITS: coverage records no event for the inner lines of a multi-line tuple of constants (it
    # is folded when compiled), so lines 30 and 31 look unexecuted although the statement ran at
    # import; the statement's first line stands for them and test_limits kills each of them
    "toypkg/calc.py:29:4:elem:delete-0": "killed",
    "toypkg/calc.py:29:6:elem:delete-1": "killed",
    "toypkg/calc.py:29:4:int:10->11": "killed",
    "toypkg/calc.py:30:4:int:20->21": "killed",
    "toypkg/calc.py:35:11:return:return-None": "killed",
    # main() is run only by a subprocess test: no in-process line, so not run
    "toypkg/boot.py:9:4:call:pass": "uncovered",
    "toypkg/boot.py:10:11:return:return-None": "uncovered",
    "toypkg/boot.py:10:11:int:0->1": "uncovered",
}
UNJUDGED = ("toypkg/calc.py:21:11:return:return-None", "toypkg/calc.py:21:17:int:1->0",
            "toypkg/state.py:1:7:int:5->6", "toypkg/state.py:10:11:return:return-None",
            "toypkg/state.py:10:18:int:1->0")
CONSUMER = "tests/test_consumer.py::test_value_from_a_fixture"
TEST_B = "tests/test_state.py::test_b_top_needs_test_a_first"
# what the whole suite says about every mutant the first run left open: (status, killing test)
CONFIRMED = {
    "toypkg/calc.py:9:15:cmp:GtE->Gt": ("survived", None),  # the test gaps stay gaps
    "toypkg/calc.py:9:18:int:18->19": ("survived", None),
    "toypkg/calc.py:13:13:arith:Mult->Div": ("survived", None),  # and the equivalent one
    "toypkg/calc.py:21:11:return:return-None": ("killed", "tests/test_toy.py::test_recall"),
    "toypkg/calc.py:21:17:int:1->0": ("survived", None),  # SEEN[-0] is SEEN[0]: equivalent
    "toypkg/spin.py:8:11:int:30->31": ("killed", CONSUMER),
    "toypkg/spin.py:8:11:return:return-None": ("killed", CONSUMER),
    "toypkg/spin.py:8:14:arith:Add->Sub": ("killed", CONSUMER),
    "toypkg/spin.py:8:16:int:1->0": ("killed", CONSUMER),
    "toypkg/state.py:1:7:int:5->6": ("killed", TEST_B),
    "toypkg/state.py:6:4:call:pass": ("killed", TEST_B),
    "toypkg/state.py:10:11:return:return-None": ("killed", TEST_B),
    "toypkg/state.py:10:18:int:1->0": ("survived", None),
}
# toy_slow: base() and extra() each cost 3 s once per process; pick() is run by test_b and test_d
# that look free in the suite pass but pay one cost each in a process of their own
SLOW_IDS = {"slowpkg/slow.py:19:11:return:return-None": "killed",
            "slowpkg/slow.py:19:17:arith:Mult->Div": "survived",  # x / 1: equivalent
            "slowpkg/slow.py:19:19:int:1->0": "killed"}


def tool(work, *extra, check=True, project=TOY, timeout_min="3"):
    cmd = [sys.executable, str(TOOL), "--project", str(project), "--python", sys.executable,
           "--work", str(work), "--timeout-min", timeout_min, *extra]
    done = subprocess.run(cmd, env=ENV, capture_output=True, text=True, timeout=600)
    if check:
        assert done.returncode == 0, done.stdout + done.stderr
    return done


def rows(work):
    lines = (Path(work) / "results.jsonl").read_text().splitlines()
    return {r["id"]: r for r in map(json.loads, lines)}


@pytest.fixture(scope="module", autouse=True)
def clean_runs_folder():
    shutil.rmtree(RUNS, ignore_errors=True)


@pytest.fixture(scope="module")
def main_run():
    work = RUNS / "main"
    done = tool(work, "--workers", "2")
    return work, done


@pytest.fixture(scope="module")
def confirm_run():
    """The same run, then --confirm; `before` is what the first run left."""
    work = RUNS / "confirm"
    tool(work, "--workers", "2")
    before = rows(work)
    before_md = (work / "survivors.md").read_text()
    done = tool(work, "--workers", "2", "--confirm")
    return work, before, before_md, done


@pytest.fixture(scope="module")
def slow_run():
    """toy_slow with the default timeout factor, then again with one that is too tight."""
    work = RUNS / "slow"
    tool(work, "--workers", "2", project=SLOW)
    first = rows(work)
    tool(work, "--workers", "2", "--fresh", "--timeout-factor", "1.5", "--timeout-min", "1",
         project=SLOW, timeout_min="1")
    return first, rows(work)


def test_a_timeout_whose_control_run_fails_is_an_error_not_a_timeout():
    # `while n:` -> `while True` never ends; the killed run leaves the stamp that makes the test
    # fail from then on, so the same tests unmutated do not pass: not a confirmed timeout
    work = RUNS / "flaky"
    tool(work, "--workers", "1", project=FLAKY)
    found = rows(work)
    assert found["flakypkg/loop.py:2:10:cond:while-False"]["status"] == "killed"
    looping = found["flakypkg/loop.py:2:10:cond:while-True"]
    assert looping["status"] == "error"
    assert looping["first_line"].startswith("timeout not confirmed") and "exit with code 1" in looping["first_line"]


def test_the_tests_of_a_mutant_run_the_quickest_alone_first(main_run):
    work, _ = main_run
    args = mutate_run.parse_args(["--project", str(TOY), "--work", str(work)])
    project = mutate_run.Project(TOY, sys.executable, None, [])
    _, mutants, *_ = mutate_run.build(project, args, lambda text: None)
    _, selector = mutate_run.load_selector(work, project, args)
    order, _ = selector.select(next(m for m in mutants if m.id == "toypkg/calc.py:5:13:arith:Add->Sub"))
    assert len(order) > 3
    assert [selector.alone[i] for i in order] == sorted(selector.alone[i] for i in order)


# ---- the generator -------------------------------------------------------------------------


def mutated(source):
    found, unplaced = mutate_run.generate("m.py", source)
    assert unplaced == []
    return sorted((m.operator, m.variant, mutate_run.apply_edits(source, m.edits)) for m in found)


GOLDEN = [
    ("y = a == b\n", [("cmp", "Eq->NotEq", "y = a != b\n")]),
    ("y = a < b <= c\n", [("cmp", "Lt->LtE", "y = a <= b <= c\n"),
                          ("cmp", "LtE->Lt", "y = a < b < c\n")]),
    ("y = a not in b\n", [("cmp", "NotIn->In", "y = a in b\n")]),
    ("y = a is not None\n", [("cmp", "IsNot->Is", "y = a is None\n")]),
    ("y = a and b or c\n", [("boolop", "And->Or", "y = a or b or c\n"),
                            ("boolop", "Or->And", "y = a and b and c\n")]),
    ("y = not a\n", [("not", "remove-not", "y =  a\n")]),
    ("y = a + b * c\n", [("arith", "Add->Sub", "y = a - b * c\n"),
                         ("arith", "Mult->Div", "y = a + b / c\n")]),
    ("y = a // b\n", [("arith", "FloorDiv->Mod", "y = a % b\n")]),
    ("n -= 1\n", [("arith", "Sub->Add", "n += 1\n"), ("int", "1->0", "n -= 0\n")]),
    ("a = 0\nb = 1\nc = 5\n", [("int", "0->1", "a = 1\nb = 1\nc = 5\n"),
                               ("int", "1->0", "a = 0\nb = 0\nc = 5\n"),
                               ("int", "5->6", "a = 0\nb = 1\nc = 6\n")]),
    ("y = True\n", [("bool", "True->False", "y = False\n")]),
    ("def f():\n    return a\n\n\ndef g():\n    return None\n",
     [("return", "return-None", "def f():\n    return None\n\n\ndef g():\n    return None\n")]),
    ("if a:\n    pass\n", [("cond", "if-False", "if False:\n    pass\n"),
                           ("cond", "if-True", "if True:\n    pass\n")]),
    ("y = b if a else c\n", [("cond", "ifexp-False", "y = b if False else c\n"),
                             ("cond", "ifexp-True", "y = b if True else c\n")]),
    ("y = [x for x in z if x]\n", [("cond", "comp-False", "y = [x for x in z if False]\n"),
                                   ("cond", "comp-True", "y = [x for x in z if True]\n")]),
    ("foo(1)\n", [("call", "pass", "pass\n"), ("int", "1->0", "foo(0)\n")]),
    ("y = {'a': b}\n", [("str", "append-X", "y = {'aX': b}\n")]),
    ("y = 'abc'\n", []),
    ("y = x in ('a', 'b')\n",
     [("cmp", "In->NotIn", "y = x not in ('a', 'b')\n"),
      ("elem", "delete-0", "y = x in ('b',)\n"), ("elem", "delete-1", "y = x in ('a',)\n"),
      ("str", "append-X", "y = x in ('aX', 'b')\n"), ("str", "append-X", "y = x in ('a', 'bX')\n")]),
    ("z = [a, b, c]\n", [("elem", "delete-0", "z = [b, c]\n"), ("elem", "delete-1", "z = [a, c]\n"),
                         ("elem", "delete-2", "z = [a, b]\n")]),
    ("t = a, b\n", [("elem", "delete-0", "t = b,\n"), ("elem", "delete-1", "t = a,\n")]),
    ("z = [\n    a,  # first\n    b,\n]\n", [("elem", "delete-0", "z = [\n    b,\n]\n"),
                                             ("elem", "delete-1", "z = [\n    a,\n]\n")]),
    ("z = [(a), b]\n", [("elem", "delete-0", "z = [b]\n"), ("elem", "delete-1", "z = [(a)]\n")]),
    ("z = ((a, b), c)\n", [("elem", "delete-0", "z = (c,)\n"), ("elem", "delete-1", "z = ((a, b),)\n"),
                           ("elem", "delete-0", "z = ((b,), c)\n"),
                           ("elem", "delete-1", "z = ((a,), c)\n")]),
    ("a, b = x\ny = d[a, b]\n", []),  # a target and a subscript are not literals to shrink
    ('s = f"{a == b} == lit"\n', [("cmp", "Eq->NotEq", 's = f"{a != b} == lit"\n')]),
    # not mutated: docstrings, annotations, __all__, __version__, TYPE_CHECKING, a pragma
    ('"""module == doc"""\n__all__ = ["a", "b"]\n__version__ = "1"\nif TYPE_CHECKING:\n    X = 1 + 2\n'
     'def f(a: int = 1) -> bool:\n    """doc == x"""\n    return a  # pragma: no mutate\n',
     [("int", "1->0", '"""module == doc"""\n__all__ = ["a", "b"]\n__version__ = "1"\n'
       'if TYPE_CHECKING:\n    X = 1 + 2\ndef f(a: int = 0) -> bool:\n    """doc == x"""\n'
       "    return a  # pragma: no mutate\n")]),
]


@pytest.mark.parametrize(("source", "expected"), GOLDEN)
def test_the_generator_makes_exactly_these_mutants(source, expected):
    assert mutated(source) == sorted(expected)


def test_a_mutant_that_does_not_compile_is_stillborn():
    (m, *_), _ = mutate_run.generate("m.py", "y = a + b\n")
    assert mutate_run.check_parses("y = a + b\n", m, "m.py")
    m.edits = [[4, 9, "(("]]
    assert not mutate_run.check_parses("y = a + b\n", m, "m.py")


def test_the_cap_per_line_keeps_different_operators_and_is_reproducible():
    found, _ = mutate_run.generate("m.py", "if a == 1 and not b == 'x':\n    pass\n")
    assert len(found) > 4
    kept, dropped = mutate_run.cap_per_line(found, 4, seed=7)
    again, _ = mutate_run.cap_per_line(found, 4, seed=7)
    assert len(kept) == 4 and len(dropped) == len(found) - 4
    assert [m.id for m in kept] == [m.id for m in again]
    assert len({m.operator for m in kept}) == 4  # one of each of four different operators first


# ---- the tool on the toy -------------------------------------------------------------------


def test_every_mutant_ends_in_the_designed_status(main_run):
    work, done = main_run
    got = rows(work)
    assert {k: v["status"] for k, v in got.items()} == EXPECTED
    for r in got.values():
        assert bool(r["killed_by"]) == (r["status"] == "killed") or r["status"] == "error"
    # P2: a mutant that only the tests that fail alone could see is never a survivor
    assert {i for i, r in got.items() if r.get("unjudged")} == set(UNJUDGED)
    for i in UNJUDGED:
        assert got[i]["status"] == "error" and got[i]["first_line"].startswith("unjudged: ")
        assert got[i]["excluded_alone_failing"] and not got[i]["killed_by"]
    only = got["toypkg/state.py:10:11:return:return-None"]  # its one test is left out
    assert only["tests_selected"] == 0 and "no selected test function passes" in only["first_line"]
    some = got["toypkg/state.py:1:7:int:5->6"]  # test_a passed, test_b was left out
    assert some["tests_selected"] == 1 and some["excluded_alone_failing"] == [TEST_B]
    assert some["tests_run"] == 1
    both = [r for r in got.values() if r["status"] == "killed" and r["id"].startswith("toypkg/boot.py")]
    assert both and all(r["tests_selected"] == 2 and r["tests_run"] == 1 for r in both)  # -x
    for i in ("toypkg/calc.py:5:13:arith:Add->Sub", "toypkg/calc.py:5:11:return:return-None"):
        assert got[i]["rerun_without"] == ["tests/test_late.py", "tests/test_late2.py"]  # one per pass
        assert got[i]["killed_by"] == "tests/test_toy.py::test_add" and got[i]["selection"] == "file"
    late = got["toypkg/calc.py:25:11:return:return-None"]
    assert late["first_line"].startswith("collection-only: tests/test_late.py, tests/test_late2.py") and not late["killed_by"]
    assert "rerun_without" not in got["toypkg/boot.py:1:11:arith:Mult->Div"]  # nothing left to rerun
    import_error = got["toypkg/boot.py:1:11:arith:Mult->Div"]
    assert import_error["first_line"] and "unsupported operand" in import_error["hint"]
    assert import_error["killed_by"] is None  # an error is never a kill
    loop = got["toypkg/spin.py:2:10:cond:while-True"]  # a real loop: the same tests, unmutated, finish
    assert loop["seconds"] >= 3 and loop["control_seconds"] < 3 and "timeout_first_s" not in loop
    assert loop["first_line"].startswith("no result in 3 s; the same tests finish in ")


def test_the_alone_runs_name_the_tests_that_fail_alone_and_the_ones_that_run_no_line(main_run):
    work, done = main_run
    alone = [json.loads(line) for line in (work / "baseline" / "alone.jsonl").read_text().splitlines()]
    assert len(alone) == 15 and {r["func"] for r in alone if r["code"] != 0} == {
        TEST_B, "tests/test_toy.py::test_recall"}
    summary = json.loads((work / "summary.json").read_text())
    assert summary["tests_failing_alone_unmutated"] == [TEST_B, "tests/test_toy.py::test_recall"]
    assert summary["baseline"]["fail_alone"] == 2
    assert summary["baseline"]["run_no_src_line"] == 2  # test_value_from_a_fixture, the subprocess test
    assert "2 test functions execute no src line in process" in done.stdout


def test_nothing_is_run_for_an_uncovered_line_and_no_mutant_sits_on_the_pragma_line(main_run):
    work, _ = main_run
    got = rows(work)
    assert all(r["tests_selected"] == 0 for r in got.values() if r["status"] == "uncovered")
    assert not [i for i in got if i.startswith("toypkg/spin.py:3:")]


def test_summary_counts_and_score_are_the_counted_ones(main_run):
    work, done = main_run
    summary = json.loads((work / "summary.json").read_text())
    total = summary["total"]
    assert {k: total[k] for k in ("mutants", "killed", "survived", "timeout", "error", "stillborn",
                                  "uncovered")} == dict(mutants=38, killed=19, survived=8, timeout=1,
                                                        error=7, stillborn=0, uncovered=3)
    assert total["score"] == 19 / 27
    assert summary["per_module"]["toypkg/calc.py"]["score"] == 11 / 14
    assert sum(c["killed"] for c in summary["per_operator"].values()) == 19
    assert summary["confirm"] == {"survivors_confirmed_by_the_whole_suite": 0, "survivors_not_confirmed": 8,
                                  "killed_by_the_whole_suite_only": 0, "unjudged_not_confirmed": 5}
    assert (summary["to_run"], summary["recorded_by_this_run"], summary["not_run_because_stopped"]) == (35, 35, 0)
    assert "results: 38 mutants recorded" in done.stdout


def test_survivors_report_says_what_was_judged_and_lists_the_errors_with_their_reason(main_run):
    text = (main_run[0] / "survivors.md").read_text()
    for survivor in ("toypkg/calc.py:9:15:cmp:GtE->Gt", "toypkg/calc.py:9:18:int:18->19",
                     "toypkg/calc.py:13:13:arith:Mult->Div", "toypkg/state.py:6:4:call:pass",
                     "toypkg/spin.py:8:11:return:return-None"):
        assert f"#### {survivor}" in text
    assert "-    return age >= 18\n+    return age > 18" in text
    assert "### is_adult" in text and "### scale" in text
    assert "#### toypkg/calc.py:5:" not in text  # a killed mutant is not listed
    assert "8 survivors, 0 confirmed against the whole suite" in text
    assert text.count("NOT CONFIRMED") == 8 and "CONSUMES a value built elsewhere" in text  # P3
    assert "- `toypkg/boot.py`: 9-10" in text  # the uncovered lines
    assert "unsupported operand" in text  # the error, with the exception line
    # P2: the unjudged mutants are listed with the tests that were left out
    line = next(x for x in text.splitlines() if x.startswith("- `toypkg/state.py:1:7:int:5->6`"))
    assert "unjudged: 1 selected test functions did not notice it" in line and f"fail alone: {TEST_B}" in line
    # P8: a timeout says how long it ran, the limit, what was expected and what the control took
    loop = next(x for x in text.splitlines() if x.startswith("- `toypkg/spin.py:2:10:cond:while-True`"))
    assert "timeout (3." in loop and "limit 3 s = factor x expected 0." in loop and "control 0." in loop
    assert "no result in 3 s; the same tests finish in 0." in loop


def test_confirm_runs_the_whole_suite_against_what_the_selected_tests_left_open(confirm_run):
    work, before, before_md, done = confirm_run
    got = rows(work)
    assert set(CONFIRMED) == {i for i, r in before.items() if r["status"] == "survived" or r.get("unjudged")}
    for i, (status, killer) in CONFIRMED.items():
        row = got[i]
        assert (row["status"], row["killed_by"]) == (status, killer), i
        assert row["confirm"] == status and row["selection"] == "whole-suite"
        assert row["status_before_confirm"] == before[i]["status"] and row["tests_selected"] == 15
    assert got["toypkg/state.py:1:7:int:5->6"]["status_before_confirm"] == "error"  # P2: not a survivor
    for i in set(before) - set(CONFIRMED):  # every other row is left as the first run made it
        assert got[i] == before[i]
    summary = json.loads((work / "summary.json").read_text())
    total = summary["total"]
    assert (total["killed"], total["survived"], total["error"], total["timeout"]) == (27, 5, 2, 1)
    assert summary["confirm"] == {"survivors_confirmed_by_the_whole_suite": 5, "survivors_not_confirmed": 0,
                                  "killed_by_the_whole_suite_only": 8, "unjudged_not_confirmed": 0}
    text = (work / "survivors.md").read_text()
    assert "5 survivors, 5 confirmed" in text and "NOT CONFIRMED" not in text and "CONFIRMED: the whole suite" in text
    assert "#### toypkg/spin.py:8:" not in text and "13 survivors" not in text
    assert "13 survivors or unjudged mutants not yet confirmed" in done.stdout
    again = tool(work, "--workers", "2", "--confirm")  # nothing left to confirm
    assert "0 survivors or unjudged mutants not yet confirmed" in again.stdout and rows(work) == got
    assert "8 survivors, 0 confirmed" in before_md


def test_every_worker_copy_is_back_to_the_original_after_the_run(main_run):
    work, _ = main_run
    for w in ("w1", "w2"):
        for item in ("src", "tests"):
            assert mutate_run.tree_digest(work / "workers" / w / item) == mutate_run.tree_digest(
                TOY / item)


def test_resume_runs_nothing_new_and_a_second_run_without_it_refuses(main_run):
    work, _ = main_run
    before = (work / "results.jsonl").read_text()
    done = tool(work, "--workers", "2", "--resume")
    assert "0 to run" in done.stdout and (work / "results.jsonl").read_text() == before
    refused = tool(work, "--workers", "2", check=False)
    assert refused.returncode == 2 and "--resume" in refused.stderr


def test_list_and_estimate_write_nothing_into_the_work_folder(main_run):
    work, _ = main_run
    before = mutate_run.tree_digest(work)
    listing = tool(work, "--list", "--per-line", "1")  # a cap that would rewrite dropped.jsonl
    estimate = tool(work, "--estimate")
    assert mutate_run.tree_digest(work) == before
    assert "dropped" in listing.stdout
    assert "upper bound" in estimate.stdout and "lower bound" in estimate.stdout
    assert "no central estimate" in estimate.stdout  # 38 mutants in 3 modules: too little to learn from


def test_the_stratified_estimate_of_a_sum_has_the_textbook_value():
    # module 1: 10 mutants, 3 sampled (1, 2, 3): sum 10 * 2; variance 10^2 (1 - 3/10) 1 / 3
    # module 2: 4 mutants, all 4 finished (5 each): sum 4 * 5 and no variance; module 3: 1 of 1
    total, se = mutate_run.stratified([(10, [1, 2, 3]), (4, [5, 5, 5, 5]), (1, [7])])
    assert total == 10 * 2 + 4 * 5 + 7
    assert se == pytest.approx((100 * 0.7 / 3) ** 0.5)


def test_a_copy_left_mutated_by_a_killed_run_is_repaired_at_the_next_start(main_run):
    work, _ = main_run
    victim = work / "workers" / "w2" / "src" / "toypkg" / "calc.py"
    victim.write_text("broken\n")
    done = tool(work, "--workers", "2", "--resume")
    assert "[w2] copy made or repaired (1 files)" in done.stdout
    assert victim.read_bytes() == (TOY / "src" / "toypkg" / "calc.py").read_bytes()


def test_the_guard_fails_when_pythonpath_points_at_the_wrong_copy(main_run):
    work, _ = main_run
    project = mutate_run.Project(TOY, sys.executable, None, [])
    w = mutate_run.Worker("g1", work / "workers" / "w1", project, work / "plugin", lambda t: None)
    w.guard()  # PYTHONPATH = the worker's own src: fine
    with pytest.raises(mutate_run.GuardError, match="not from the worker copy"):
        w.guard(pythonpath_first=TOY / "src")  # the original project's src comes first


# ---- P1: a one-time cost that the suite pass charges to someone else -----------------------


def test_a_test_that_pays_a_one_time_cost_in_a_process_of_its_own_is_not_timed_out_by_the_floor(slow_run):
    first, _ = slow_run
    assert {k: v["status"] for k, v in first.items()} == SLOW_IDS
    # every run needed more than the 3 s floor (the fresh process pays a 3 s cost that the suite
    # pass charged to test_a and test_c); the old rule max(3, 5 x ~0 s) timed all three out
    assert all(r["seconds"] > 3 for r in first.values())
    survivor = first["slowpkg/slow.py:19:17:arith:Mult->Div"]
    assert survivor["seconds"] > 6 and survivor["timeout_s"] > survivor["seconds"]
    assert not [r for r in first.values() if "timeout_first_s" in r or r["status"] == "timeout"]


def test_a_timeout_that_proves_too_tight_is_run_again_with_the_limit_the_unmutated_tests_need(slow_run):
    _, second = slow_run
    assert {k: v["status"] for k, v in second.items()} == SLOW_IDS
    survivor = second["slowpkg/slow.py:19:17:arith:Mult->Div"]
    # two different caches: the cost model counts the larger one only, factor 1.5 is too tight, the
    # first run ran out, the same tests unmutated took about 6.4 s, and the second run had room
    assert survivor["timeout_first_s"] < 6 and survivor["timeout_s"] > 9
    assert survivor["seconds"] > survivor["timeout_first_s"] + 6  # first run + control + second run
    assert not [r for r in second.values() if r["status"] == "timeout"]


# ---- P5, the seed -------------------------------------------------------------------------


def test_same_seed_same_sample_and_the_cap_is_listed_and_nothing_is_written(tmp_path):
    def dropped(seed):
        work = tmp_path / f"seed{seed}"
        done = tool(work, "--list", "--per-line", "1", "--seed", str(seed), "--show-dropped")
        assert not work.exists()  # --list writes nothing, not even the folder
        lines = done.stdout.split("\ndropped:\n")[1].splitlines()
        return done, [json.loads(line) for line in lines]

    done1, first = dropped(1)
    _, again = dropped(1)
    _, other = dropped(2)
    assert first == again and first != other
    assert len(first) == 19 and {d["reason"] for d in first} == {"line-cap(1)"}  # 38 mutants, 19 lines
    assert "19 dropped" in done1.stdout


# ---- signals: P6 and P7 --------------------------------------------------------------------


def test_after_a_stop_no_test_run_is_started(tmp_path):
    project = mutate_run.Project(TOY, sys.executable, None, [])
    w = mutate_run.Worker("s1", tmp_path / "w", project, tmp_path / "plugin", lambda t: None)
    mutate_run.STOP.set()
    try:
        with pytest.raises(mutate_run.Stopped):
            w.pytest(["tests"], timeout=5)
    finally:
        mutate_run.STOP.clear()
    assert not w.tmp.exists()  # it stopped before it touched anything


def test_sigterm_during_the_baseline_stops_at_once_and_leaves_no_test_process():
    work = RUNS / "signal_baseline"
    cmd = [sys.executable, str(TOOL), "--project", str(SLOW), "--python", sys.executable, "--work",
           str(work), "--workers", "2"]
    proc = subprocess.Popen(cmd, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in proc.stdout:  # the coverage pass of the suite has started: its tests sleep 3 s each
        if "under 'coverage run'" in line:
            break
    time.sleep(1.5)
    sent = time.monotonic()
    proc.send_signal(signal.SIGTERM)
    output, _ = proc.communicate(timeout=60)
    assert time.monotonic() - sent < 5 and proc.returncode == 3, output
    time.sleep(0.5)
    left = subprocess.run(["pgrep", "-f", str(work / "workers")], capture_output=True, text=True)
    assert left.stdout.strip() == "", "a test process of the stopped baseline is still alive"
    assert not (work / "results.jsonl").exists()


def test_sigterm_in_the_middle_of_a_mutant_restores_the_file_and_records_nothing_for_it():
    work = RUNS / "signal"
    cmd = [sys.executable, str(TOOL), "--project", str(TOY), "--python", sys.executable, "--work",
           str(work), "--workers", "1", "--timeout-min", "60"]
    proc = subprocess.Popen(cmd, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True)
    victim = work / "workers" / "w1" / "src" / "toypkg" / "spin.py"
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:  # wait until the endless `while True` mutant is in place
        if victim.exists() and "while True" in victim.read_text():
            break
        time.sleep(0.02)
    else:
        proc.kill()
        pytest.fail("the while-True mutant never appeared")
    time.sleep(0.5)  # let its pytest start
    proc.send_signal(signal.SIGTERM)
    output, _ = proc.communicate(timeout=60)
    assert proc.returncode == 3 and "stopped early" in output, output
    assert victim.read_bytes() == (TOY / "src" / "toypkg" / "spin.py").read_bytes()
    assert "toypkg/spin.py:2:10:cond:while-True" not in rows(work)
    left = subprocess.run(["pgrep", "-f", str(work / "workers")], capture_output=True, text=True)
    assert left.stdout.strip() == "", "a test process of the stopped run is still alive"
    # P7: the mutants not run are those to run minus those recorded, the one in flight included
    summary = json.loads((work / "summary.json").read_text())
    recorded = [r for r in rows(work).values() if r["status"] not in ("uncovered", "stillborn")]
    assert summary["recorded_by_this_run"] == len(recorded)
    assert summary["not_run_because_stopped"] == summary["to_run"] - len(recorded) > 0
    assert (f"stopped early; {summary['not_run_because_stopped']} of the {summary['to_run']} "
            "mutants to run were not recorded") in output
