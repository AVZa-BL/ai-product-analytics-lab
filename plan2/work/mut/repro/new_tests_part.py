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
    assert len(first) == 22 and {d["reason"] for d in first} == {"line-cap(1)"}  # 38 mutants, 16 lines
    assert "22 dropped" in done1.stdout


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
