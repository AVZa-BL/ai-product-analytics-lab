"""Self-test of mutate_run.py: a golden test of the mutant generator, and the tool run on the toy
project in toy/ (src/toypkg, tests/test_toy.py), whose mutants were designed to end in every status.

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
RUNS = HERE / "_runs"
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}

# Every mutant of the toy and the status it was designed to end in (and why).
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
    # recall(): its test only passes after test_remember, so its failure under a mutant is no
    # kill (it fails alone on the unmutated code too); it is left out and nothing else covers recall
    "toypkg/calc.py:21:11:return:return-None": "error",
    "toypkg/calc.py:21:17:int:1->0": "error",
    # countdown(): `while True` never ends; the `n -= 1` line has a pragma and no mutant
    "toypkg/spin.py:2:10:cond:while-True": "timeout",
    "toypkg/spin.py:2:10:cond:while-False": "killed",
    "toypkg/spin.py:2:12:cmp:Gt->GtE": "killed",
    "toypkg/spin.py:2:14:int:0->1": "killed",
    "toypkg/spin.py:4:11:return:return-None": "killed",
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


def tool(work, *extra, check=True):
    cmd = [sys.executable, str(TOOL), "--project", str(TOY), "--python", sys.executable,
           "--work", str(work), "--timeout-min", "3", *extra]
    done = subprocess.run(cmd, env=ENV, capture_output=True, text=True, timeout=300)
    if check:
        assert done.returncode == 0, done.stdout + done.stderr
    return done


def rows(work):
    lines = (Path(work) / "results.jsonl").read_text().splitlines()
    return {r["id"]: r for r in map(json.loads, lines)}


@pytest.fixture(scope="module")
def main_run():
    shutil.rmtree(RUNS, ignore_errors=True)
    work = RUNS / "main"
    done = tool(work, "--workers", "2")
    return work, done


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
    assert all(r["first_line"].startswith("no selected test function can be judged")
               and r["excluded_alone_failing"] == ["tests/test_toy.py::test_recall"]
               for r in got.values() if r["id"].startswith("toypkg/calc.py:21:"))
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
    assert got["toypkg/spin.py:2:10:cond:while-True"]["seconds"] >= 3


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
                                  "uncovered")} == dict(mutants=30, killed=19, survived=3, timeout=1,
                                                        error=4, stillborn=0, uncovered=3)
    assert summary["tests_failing_alone_unmutated"] == ["tests/test_toy.py::test_recall"]
    assert total["score"] == 19 / 22
    assert summary["per_module"]["toypkg/calc.py"]["score"] == 11 / 14
    assert sum(c["killed"] for c in summary["per_operator"].values()) == 19
    assert "results: 30 mutants recorded" in done.stdout


def test_survivors_report_has_the_diff_and_the_three_survivors_only(main_run):
    text = (main_run[0] / "survivors.md").read_text()
    for survivor in ("toypkg/calc.py:9:15:cmp:GtE->Gt", "toypkg/calc.py:9:18:int:18->19",
                     "toypkg/calc.py:13:13:arith:Mult->Div"):
        assert f"#### {survivor}" in text
    assert "-    return age >= 18\n+    return age > 18" in text
    assert "### is_adult" in text and "### scale" in text
    assert "#### toypkg/calc.py:5:" not in text  # a killed mutant is not listed
    assert "- `toypkg/boot.py`: 9-10" in text  # the uncovered lines
    assert "unsupported operand" in text  # the error, with the exception line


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


def test_same_seed_same_sample_and_the_cap_is_recorded(tmp_path):
    def dropped(seed):
        work = tmp_path / f"seed{seed}"
        done = tool(work, "--list", "--per-line", "1", "--seed", str(seed))
        return done, [json.loads(line) for line in (work / "dropped.jsonl").read_text().splitlines()]

    done1, first = dropped(1)
    _, again = dropped(1)
    _, other = dropped(2)
    assert first == again and first != other
    assert len(first) == 15 and {d["reason"] for d in first} == {"line-cap(1)"}  # 30 mutants, 15 lines
    assert "15 dropped" in done1.stdout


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
