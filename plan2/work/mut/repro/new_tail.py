def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--project", default=str(DEFAULT_PROJECT), help="project root (src/, tests/)")
    p.add_argument("--python", help="interpreter that runs the tests (default <project>/.venv/bin/python)")
    p.add_argument("--package", help="the package under src/ (default: the only one)")
    p.add_argument("--work", default=str(HERE / "run"), help="folder for copies, baseline, results")
    p.add_argument("--modules", help="only modules whose path contains one of these (comma separated)")
    p.add_argument("--max-per-module", type=int, help="keep a seeded random sample of this size")
    p.add_argument("--per-line", type=int, default=4, help="most mutants on one source line (4)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--timeout-factor", type=float, default=5.0)
    p.add_argument("--timeout-min", type=float, default=20.0, help="seconds, the floor of the timeout")
    p.add_argument("--alone-timeout", type=float, default=600.0,
                   help="seconds a test function may take when run alone in the baseline (600)")
    p.add_argument("--import-rule", choices=("wide", "strict"), default="wide",
                   help="wide (default): a line that ever ran outside a test function selects the "
                        "tests of the whole file; strict: only a line no test function covers")
    p.add_argument("--copy", action="append", default=[], help="one more file or folder to copy")
    p.add_argument("--show-dropped", action="store_true", help="with --list: print every dropped mutant")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="count mutants, run nothing, write nothing")
    mode.add_argument("--estimate", action="store_true", help="estimate the run, write nothing")
    mode.add_argument("--baseline", action="store_true", help="make (or reuse) the baseline, run nothing")
    mode.add_argument("--confirm", action="store_true",
                      help="run the whole suite against every survivor (and every unjudged mutant) "
                           "not confirmed yet; --modules limits which")
    mode.add_argument("--resume", action="store_true", help="skip ids already in results.jsonl")
    mode.add_argument("--fresh", action="store_true", help="move old results aside, start again")
    p.add_argument("--rebaseline", action="store_true", help="make the baseline again")
    return p.parse_args(argv)


def build(project: Project, args, out):
    """Every mutant of the selected modules, after the cap and the parse check."""
    src_root = project.root / "src"
    files = sorted((src_root / project.package).rglob("*.py"))
    wanted = [s for s in (args.modules or "").split(",") if s]
    texts, mutants, dropped, stillborn, generated = {}, [], [], [], 0
    for path in files:
        module = str(path.relative_to(src_root))
        if wanted and not any(w in module for w in wanted):
            continue
        text = path.read_bytes().decode("utf-8")
        texts[module] = text
        found, unplaced = generate(module, text)
        generated += len(found)
        dropped += [{"id": None, **u} for u in unplaced]
        kept, capped = cap_per_line(found, args.per_line, args.seed)
        dropped += [{"id": m.id, "module": module, "reason": f"line-cap({args.per_line})"}
                    for m in capped]
        kept.sort(key=lambda m: (m.line, m.col, m.operator, m.variant))
        if args.max_per_module is not None and len(kept) > args.max_per_module:
            rng = random.Random(f"{args.seed}|{module}|max")
            chosen = {m.id for m in rng.sample(kept, args.max_per_module)}
            dropped += [{"id": m.id, "module": module, "reason": f"max-per-module({args.max_per_module})"}
                        for m in kept if m.id not in chosen]
            kept = [m for m in kept if m.id in chosen]
        for m in kept:
            if check_parses(text, m, module):
                mutants.append(m)
            else:
                m.status = "stillborn"
                stillborn.append(m)
    return texts, mutants, stillborn, dropped, generated


def print_list(mutants, stillborn, dropped, generated, selector, out, show_dropped=False):
    per_module = collections.defaultdict(collections.Counter)
    per_op = collections.defaultdict(collections.Counter)
    for m in mutants:
        per_module[m.module]["mutants"] += 1
        per_op[m.operator]["mutants"] += 1
    for m in stillborn:
        per_module[m.module]["stillborn"] += 1
        per_op[m.operator]["stillborn"] += 1
    for d in dropped:
        key = "dropped"
        per_module[d["module"]][key] += 1
    if selector:
        for m in mutants:
            funcs, why = selector.select(m)
            if funcs is None:
                per_module[m.module]["uncovered"] += 1
                per_op[m.operator]["uncovered"] += 1
    out(f"generated {generated} mutants; kept {len(mutants) + len(stillborn)} after the caps "
        f"({len(dropped)} dropped; a run lists them in dropped.jsonl, --show-dropped here); "
        f"{len(stillborn)} stillborn")
    cols = ("mutants", "stillborn", "dropped", "uncovered")
    out(f"{'module':<50}" + "".join(f"{c:>11}" for c in cols))
    for module in sorted(per_module):
        out(f"{module:<50}" + "".join(f"{per_module[module][c]:>11}" for c in cols))
    out(f"\n{'operator':<50}" + "".join(f"{c:>11}" for c in cols[:2] + cols[3:]))
    for op in sorted(per_op):
        out(f"{op:<50}" + "".join(f"{per_op[op][c]:>11}" for c in cols[:2] + cols[3:]))
    if not selector:
        out("\n(no baseline yet, so no 'uncovered' counts: they appear once a run has made one)")
    if show_dropped:
        out("\ndropped:")
        for d in dropped:
            out(json.dumps(d))


def estimate(mutants, selector, meta, results, workers, out):
    """Hours of a run. Two bounds that hold whatever the tests do, and a central value that is
    given only when enough mutants have finished, in enough modules, to measure what a mutant
    really costs.

    full(S): what a fresh process needs for all the selected tests S (a survivor pays it).
    first(S): what a fresh process needs to run the first of them (the least a kill pays).
    Both come from the suite seconds and the alone-runs, see Selector.full_seconds."""
    if not selector.complete:
        raise Stop("the alone-runs are not complete: run --baseline (or any run) first")
    n_funcs = len(selector.funcs)
    big = sum(1 for b in selector.build if b >= 5)
    out(f"fixed cost of one pytest run {selector.overhead:.2f} s; {big} of {n_funcs} test functions "
        f"pay a one-time cost of 5 s or more when they are the first of a process (largest "
        f"{max(selector.build):.1f} s), which the suite seconds do not show")
    per = {}  # mutant id -> (module, full seconds, first seconds)
    for m in mutants:
        funcs, _ = selector.select(m)
        if funcs is None:
            continue
        keep = [i for i in funcs if i not in selector.fails_alone]
        if keep:
            per[m.id] = (m.module, selector.full_seconds(keep), selector.first_seconds(keep))
    per_module = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for module, full, first in per.values():
        per_module[module][0] += 1
        per_module[module][1] += full
        per_module[module][2] += first
    total_full = sum(v[1] for v in per_module.values())
    total_first = sum(v[2] for v in per_module.values())
    out(f"{'module':<50}{'runnable':>9}{'all survive h':>15}{'all killed first h':>20}   (one worker)")
    for module in sorted(per_module, key=lambda k: -per_module[k][1]):
        n, full, first = per_module[module]
        out(f"{module:<50}{n:>9}{full / 3600:>15.2f}{first / 3600:>20.2f}")
    w = workers
    out(f"runnable mutants {len(per)} in {len(per_module)} modules; with {w} workers:")
    out(f"  upper bound {total_full / w / 3600:.1f} h  (every mutant survives: it runs all its tests)")
    out(f"  lower bound {total_first / w / 3600:.1f} h  (every mutant is killed by the first test it runs)")
    finished = [r for r in results.values() if r["id"] in per and r.get("seconds")
                and r["status"] in ("killed", "survived", "timeout", "error")]
    modules = collections.defaultdict(list)
    for r in finished:
        modules[r["module"]].append(r["seconds"] / per[r["id"]][1])
    out(f"finished mutants to learn from: {len(finished)} in {len(modules)} modules "
        + ", ".join(f"{s} {sum(r['status'] == s for r in finished)}"
                    for s in ("killed", "survived", "timeout", "error")))
    if len(finished) >= 100 and len(modules) >= 5:
        pooled = statistics.mean(x for v in modules.values() for x in v)
        ratio = {k: statistics.mean(v) if len(v) >= 3 else pooled for k, v in modules.items()}
        seen = sorted(v for k, v in ratio.items() if len(modules[k]) >= 3)
        central = sum(ratio.get(k, pooled) * per_module[k][1] for k in per_module)
        out(f"  time spent / full(S), per mutant: pooled mean {pooled:.3f}; per module (with 3 or more "
            f"finished) from {seen[0]:.3f} to {seen[-1]:.3f}")
        out(f"  central {central / w / 3600:.1f} h  (each module at its own measured ratio, the pooled "
            f"one where fewer than 3 finished)")
        out(f"  if every module behaved like the quickest / the slowest measured: "
            f"{seen[0] * total_full / w / 3600:.1f} h / {seen[-1] * total_full / w / 3600:.1f} h")
    else:
        out("  no central estimate: it needs 100 finished mutants in 5 modules or more (a sample over "
            "all modules: --max-per-module N). The bounds above are all that is known.")
    s = [r for r in finished if r["status"] in ("killed", "survived")]
    if s:
        rate = sum(r["status"] == "survived" for r in s) / len(s)
        out(f"confirm stage (optional, --confirm): the survival rate so far is {rate:.3f}; "
            f"{rate * len(per):.0f} survivors x {meta['seconds_plain']:.0f} s (the suite) / {w} workers = "
            f"{rate * len(per) * meta['seconds_plain'] / w / 3600:.1f} h")


def load_selector(work: Path, project: Project, args):
    """(meta, selector) of the saved baseline when it fits the sources, else (None, None)."""
    meta_path = work / "baseline" / "meta.json"
    if not meta_path.exists():
        return None, None
    saved = json.loads(meta_path.read_text())
    if saved.get("fingerprint") != project.fingerprint():
        return None, None
    alone = load_alone(work, saved["fingerprint"])
    return saved, Selector(work, saved, work / "workers" / "w1" / "src", args.import_rule == "wide", alone)


def main(argv=None) -> int:
    args = parse_args(argv)
    if sys.version_info[:2] != (3, 12):
        print(f"warning: running under Python {sys.version.split()[0]}; the project is 3.12",
              file=sys.stderr)
    root = Path(args.project).resolve()
    python = args.python or str(root / ".venv" / "bin" / "python")
    if not Path(python).exists():
        python = sys.executable
    work = Path(args.work).resolve()
    out = lambda text: print(text, flush=True)  # noqa: E731
    try:
        project = Project(root, python, args.package, args.copy)
        have = subprocess.run([python, "-c", "import sys; print(sys.version_info[:2])"],
                              capture_output=True, text=True).stdout.strip()
        if have != str(sys.version_info[:2]):
            raise Stop(f"the test interpreter is Python {have} but the tool runs on "
                       f"{sys.version_info[:2]}: the 'still parses' check would not match")
        if args.list or args.estimate:  # these two write nothing, not even the work folder
            texts, mutants, stillborn, dropped, generated = build(project, args, out)
            meta, selector = load_selector(work, project, args)
            if args.list:
                print_list(mutants, stillborn, dropped, generated, selector, out, args.show_dropped)
                return 0
            if selector is None:
                raise Stop("no baseline for these sources yet: run --baseline to make it")
            estimate(mutants, selector, meta, load_results(work / "results.jsonl"), args.workers, out)
            return 0
        work.mkdir(parents=True, exist_ok=True)
        install_signal_handlers()
        if args.baseline:
            prepare(args, project, work, out)
            return 0
        if args.confirm:
            return run_confirm(args, project, work, out)
        texts, mutants, stillborn, dropped, generated = build(project, args, out)
        return run_all(args, project, work, texts, mutants, stillborn, dropped, generated, out)
    except Stop as error:
        print(f"mutate_run: {error}", file=sys.stderr)
        return 2
    except Stopped:
        print("stopped by a signal; nothing is left mutated; --resume continues", file=sys.stderr)
        return 3


def prepare(args, project, work, out):
    """The workers, the baseline (made once), the alone-runs (made once) and the selector."""
    workers = [Worker(f"w{i + 1}", work / "workers" / f"w{i + 1}", project, work / "plugin", out)
               for i in range(max(args.workers, 1))]
    (work / "plugin").mkdir(exist_ok=True)
    (work / "plugin" / "mut_plugin.py").write_text(PLUGIN)
    workers[0].prepare()  # the first worker also runs the baseline
    meta = make_baseline(work, project, workers[0], out, args.rebaseline)
    if args.rebaseline:
        alone_file(work).unlink(missing_ok=True)
    alone = make_alone(work, project, workers, meta, args, out)
    selector = Selector(work, meta, workers[0].src, args.import_rule == "wide", alone)
    if selector.unmapped:
        out(f"baseline: {len(selector.unmapped)} coverage contexts matched no collected test "
            f"(treated like import-time lines): {list(selector.unmapped)[:3]}")
    n = len(selector.funcs)
    big = [i for i in range(n) if selector.build[i] >= 5]
    failing = [selector.funcs[i] for i in sorted(selector.fails_alone)]
    out(f"baseline: {len(meta['items'])} tests in {n} test functions; coverage pass "
        f"{meta['seconds_coverage']} s, plain pass {meta['seconds_plain']} s, fixed cost of one pytest "
        f"run {meta['overhead_seconds']} s ({meta['probe_test']})")
    out(f"baseline: {len(big)} test functions pay a one-time cost of 5 s or more when run alone "
        f"(largest {max(selector.build):.1f} s); the timeouts and the estimate count it")
    out(f"baseline: {len(failing)} test functions fail when run alone on the unmutated code: "
        f"they are left out of the mutant runs and a mutant they might notice is 'unjudged'"
        + (f" ({', '.join(failing[:3])})" if failing else ""))
    out(f"baseline: {len(selector.blind)} test functions execute no src line in process: only the "
        "name rule (tests of files named like the module) and --confirm can reach them")
    return workers, meta, selector


def execute(ctx: Context, workers: list, todo: list, out):
    """Run the jobs on the workers; returns the list of problems found at the end."""
    jobs: queue.Queue = queue.Queue()
    for item in todo:
        jobs.put(item)
    ctx.total = len(todo)

    def leave():  # last line of defence, also on an exception in the main thread
        STOP.set()
        kill_all()
        for w in workers:
            restore_worker(ctx, w)

    import atexit

    atexit.register(leave)
    threads = []
    for w in workers:
        t = threading.Thread(target=worker_loop, args=(ctx, w, jobs), name=w.name)
        t.start()
        threads.append(t)
    while any(t.is_alive() for t in threads):
        for t in threads:
            t.join(0.3)
    ctx.results.close()
    bad = []
    for w in workers:  # nothing may be left mutated, whatever happened
        for module, text in ctx.texts.items():
            if (w.src / module).read_bytes() != text.encode():
                bad.append(f"{w.name}: {module} is still mutated")
        if tree_digest(w.dir / "tests") != tree_digest(ctx.project.root / "tests"):
            bad.append(f"{w.name}: tests/ differs from the original")
    return bad


def finish(args, project, work, ctx, texts, selector, meta, bad, extra, out) -> int:
    """summary.json, survivors.md, the printed tables; the exit code."""
    # the mutants that were not recorded: not started, or running when the signal came
    not_run = ctx.total - ctx.done
    summary_extra = {
        "project": str(project.root), "python": project.python, "seed": args.seed,
        "per_line": args.per_line, "max_per_module": args.max_per_module,
        "modules_filter": args.modules, "workers": args.workers,
        "timeout_factor": args.timeout_factor, "timeout_min": args.timeout_min,
        "to_run": ctx.total, "recorded_by_this_run": ctx.done, "not_run_because_stopped": not_run,
        "faults": ctx.faults + bad, "wall_seconds": round(time.monotonic() - ctx.started, 1),
        "baseline": {k: meta[k] for k in ("seconds_coverage", "seconds_plain",
                                          "overhead_seconds", "made")} | {
            "tests_collected": len(meta["items"]), "test_functions": len(selector.funcs),
            "fail_alone": len(selector.fails_alone), "run_no_src_line": len(selector.blind)},
        "tests_failing_alone_unmutated": [selector.funcs[i] for i in sorted(selector.fails_alone)],
        "unmapped_contexts": len(selector.unmapped), **extra}
    write_reports(work, texts, summary_extra, out)
    for line in ctx.faults + bad:
        out(f"FAULT: {line}")
    if STOP.is_set() or ctx.faults or bad:
        out(f"stopped early; {not_run} of the {ctx.total} mutants to run were not recorded "
            "(not started, or running when the signal came); use --resume to continue")
        return 3
    return 0


def run_all(args, project, work, texts, mutants, stillborn, dropped, generated, out):
    results_path = work / "results.jsonl"
    if results_path.exists() and results_path.stat().st_size and not (args.resume or args.fresh):
        raise Stop(f"{results_path} exists: pass --resume to continue it or --fresh to start again")
    if args.fresh:
        old = work / time.strftime("old-%Y%m%d-%H%M%S")
        old.mkdir()
        for name in ("results.jsonl", "summary.json", "survivors.md"):
            if (work / name).exists():
                shutil.move(str(work / name), old / name)
        out(f"--fresh: previous results moved to {old}")
    workers, meta, selector = prepare(args, project, work, out)
    # what this run left out and why (a --list shows the same counts and writes nothing)
    (work / "dropped.jsonl").write_text("".join(json.dumps(d) + "\n" for d in dropped))
    results = load_results(results_path)
    todo, rows_now = [], []
    for m in stillborn:
        if m.id not in results:
            rows_now.append(row_of(m, "stillborn"))
    for m in mutants:
        if m.id in results:
            continue
        funcs, kind = selector.select(m)
        if funcs is None:
            rows_now.append(row_of(m, "uncovered", reason=kind))
        else:
            todo.append((m, funcs, kind))
    ctx = Context(args, project, work, meta, selector, texts)
    for row in rows_now:
        ctx.results.write(json.dumps(row) + "\n")
    ctx.results.flush()
    kinds = collections.Counter(k for _, _, k in todo)
    out(f"{generated} mutants generated, {len(dropped)} dropped by the caps (dropped.jsonl), "
        f"{len(stillborn)} stillborn, {sum(r['status'] == 'uncovered' for r in rows_now)} uncovered "
        f"(not run), {len(results)} already in results.jsonl (skipped), {len(todo)} to run "
        f"({kinds['line']} by line coverage, {kinds['file']} by file-wide selection), "
        f"{args.workers} workers")
    bad = execute(ctx, workers, todo, out)
    return finish(args, project, work, ctx, texts, selector, meta, bad,
                  {"mode": "run", "generated": generated, "dropped": len(dropped),
                   "dropped_file": "dropped.jsonl"}, out)


def run_confirm(args, project, work, out):
    """The whole suite against each survivor (and unjudged mutant) that is not confirmed yet."""
    results_path = work / "results.jsonl"
    rows = load_results(results_path)
    if not rows:
        raise Stop(f"{results_path} is empty or missing: nothing to confirm")
    wanted = [s for s in (args.modules or "").split(",") if s]
    targets = {i: r for i, r in rows.items()
               if (r["status"] == "survived" or (r["status"] == "error" and r.get("unjudged")))
               and not r.get("confirm") and (not wanted or any(w in r["module"] for w in wanted))}
    workers, meta, selector = prepare(args, project, work, out)
    funcs = list(range(len(selector.funcs)))  # the whole suite, in its own order
    texts = {}
    for module in {r["module"] for r in targets.values()}:
        texts[module] = (project.root / "src" / module).read_bytes().decode("utf-8")
    todo = [(mutant_from_row(r), funcs, "whole-suite") for r in
            sorted(targets.values(), key=lambda r: (r["module"], r["line"], r["col"]))]
    out(f"confirm: {len(todo)} survivors or unjudged mutants not yet confirmed, each against the whole "
        f"suite ({len(funcs)} test functions, about {meta['seconds_plain']:.0f} s a run), {args.workers} "
        f"workers; {len(rows) - len(targets)} other rows left as they are")
    ctx = Context(args, project, work, meta, selector, texts, confirm_from=targets)
    bad = execute(ctx, workers, todo, out)
    return finish(args, project, work, ctx, texts, selector, meta, bad, {"mode": "confirm"}, out)


def install_signal_handlers():
    """Ctrl-C, kill and hangup stop the tool cleanly, in every phase (the baseline included): a
    running pytest is killed, no new one starts, the files are restored by their workers."""
    def handler(signum, frame):
        if not STOP.is_set():
            print(f"signal {signum}: stopping, killing running tests, restoring files ...", flush=True)
        STOP.set()
        kill_all()

    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, handler)


if __name__ == "__main__":
    sys.exit(main())
