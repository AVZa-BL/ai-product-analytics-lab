"""Sabotage the tool in a temp copy, one defect at a time, and see whether the self-test notices.
Usage: run_sab.py [name ...]   (all when none given). Results in results.txt next to this file."""
import re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = HERE.parent.parent
PY = sys.argv[0] and sys.executable
SRC = (M / "mutate_run.py").read_text()

S = {}
def sab(name, *pairs):
    S[name] = pairs

# ---- the features of this round
sab("no_fails_alone_exclusion",
    ("    keep = [i for i in funcs if whole_suite or i not in sel.fails_alone]\n"
     "    excluded = [] if whole_suite else [sel.funcs[i] for i in funcs if i in sel.fails_alone]",
     "    keep = list(funcs)\n    excluded = []"))
sab("no_one_time_cost", ("max(0.0, a - self.overhead - self.seconds[i])", "0.0"))
sab("handlers_installed_after_the_baseline",
    ("        install_signal_handlers()\n        if args.baseline:", "        if args.baseline:"),
    ("    for item in todo:\n        jobs.put(item)\n    ctx.total = len(todo)",
     "    for item in todo:\n        jobs.put(item)\n    ctx.total = len(todo)\n    install_signal_handlers()"))
sab("no_stop_check_before_a_run",
    ("        if STOP.is_set():\n            raise Stopped()\n        shutil.rmtree(self.tmp, ignore_errors=True)",
     "        shutil.rmtree(self.tmp, ignore_errors=True)"))
sab("no_stop_check_after_a_run",
    ("        if STOP.is_set():\n            raise Stopped()\n        data = {}", "        data = {}"))
sab("no_retry_with_a_larger_limit", ("and timeout < factor * control.seconds", "and False"))
sab("timeout_without_the_control_verdict", ("        if control.code != 0 or control.timed_out:", "        if False:"))
sab("list_and_estimate_write_dropped",
    ("            texts, mutants, stillborn, dropped, generated = build(project, args, out)\n"
     "            meta, selector = load_selector(work, project, args)",
     "            texts, mutants, stillborn, dropped, generated = build(project, args, out)\n"
     "            work.mkdir(parents=True, exist_ok=True)\n"
     "            (work / 'dropped.jsonl').write_text(''.join(json.dumps(d) + '\\n' for d in dropped))\n"
     "            meta, selector = load_selector(work, project, args)"))
sab("confirm_leaves_out_the_failing_alone", ("row = run_job(ctx, w, m, funcs, kind, whole_suite=True)",
                                            "row = run_job(ctx, w, m, funcs, kind, whole_suite=False)"))
sab("not_run_forgets_the_one_in_flight", ("not_run = ctx.total - ctx.done", "not_run = max(0, ctx.total - ctx.done - 1)"))
sab("order_by_the_suite_seconds",
    ("cost = lambda i: self.alone[i] if self.alone[i] is not None else self.seconds[i]",
     "cost = lambda i: self.seconds[i]"))
sab("central_estimate_always", ("if len(finished) >= 100 and len(sample) >= 5 and not thin:", "if True:"))
sab("stratified_without_the_finite_population_factor", ("size * size * (1 - n / size) *", "size * size *"))
sab("unjudged_counted_as_survived", ("        if excluded:\n            return row_of(m, \"error\", unjudged=True,",
                                     "        if False:\n            return row_of(m, \"error\", unjudged=True,"))
# ---- the earlier ones
sab("no_restore", ("        seen = path.read_bytes()\n        path.write_bytes(orig_bytes)", "        seen = path.read_bytes()"))
sab("no_guard", ("        if got != want:", "        if False:"))
sab("no_pragma", ("        if marked:\n            return", "        if False:\n            return"))
sab("single_collection_repeat",
    ("if broken and left and len(left) < len(nodeids):", "if broken and left and len(left) < len(nodeids) and not dropped_files:"))
sab("no_statement_fallback", ("if not seen and m.stmt in per_line:", "if False:"))
sab("timeout_counted_as_a_kill",
    ("    if run.timed_out:\n        if control.code != 0",
     "    if run.timed_out:\n        return row_of(m, 'killed', killed_by='timeout', kill_phase='call', **extra)\n        if control.code != 0"))
sab("no_stop_at_first_failure", ("*([\"-x\"] if stop_at_first else [])", "*[]"))


def run(name):
    folder = HERE / name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    text = SRC
    for old, new in S[name]:
        assert text.count(old) == 1, (name, text.count(old), old[:60])
        text = text.replace(old, new)
    (folder / "mutate_run.py").write_text(text)
    (folder / "pylib").symlink_to(M / "pylib")
    shutil.copytree(M / "selftest", folder / "selftest", ignore=shutil.ignore_patterns("_runs", "__pycache__"))
    started = time.time()
    done = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-x", "-q", "--tb=no", "-rf",
                           "selftest/test_selftest.py"], cwd=folder, capture_output=True, text=True,
                          env={**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1"})
    failed = [x[1] for x in re.findall(r"^(FAILED|ERROR) (\S+)", done.stdout, re.M)]
    tail = done.stdout.strip().split("\n")[-1]
    line = f"{name:<52} {'CAUGHT by ' + failed[0].split('::')[-1] if failed else 'NOT CAUGHT':<90} {time.time() - started:5.0f}s  [{tail}]"
    print(line, flush=True)
    with open(HERE / "results.txt", "a") as f:
        f.write(line + "\n")
    shutil.rmtree(folder / "selftest" / "_runs", ignore_errors=True)


if __name__ == "__main__":
    names = sys.argv[1:] or list(S)
    for n in names:
        run(n)
