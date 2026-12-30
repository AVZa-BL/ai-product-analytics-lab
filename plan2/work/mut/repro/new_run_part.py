class Context:
    def __init__(self, args, project, work, meta, selector, texts, confirm_from=None):
        self.args, self.project, self.work, self.meta = args, project, work, meta
        self.selector, self.texts = selector, texts
        self.confirm_from = confirm_from  # --confirm: the rows to confirm, by id
        self.lock = threading.Lock()
        self.results = open(work / "results.jsonl", "a", encoding="utf-8")
        self.done = 0
        self.total = 0
        self.started = time.monotonic()
        self.faults: list[str] = []

    def say(self, text):
        with self.lock:
            print(text, flush=True)

    def record(self, row: dict):
        with self.lock:
            self.results.write(json.dumps(row) + "\n")
            self.results.flush()
            self.done += 1
            n, total = self.done, self.total
        elapsed = time.monotonic() - self.started
        eta = elapsed / n * (total - n) if n else 0
        self.say(f"[{n}/{total}] {row['status']:<9} {row['seconds']:6.1f}s  {row['id']}"
                 + (f"  <- {row['killed_by']}" if row.get("killed_by") else "")
                 + (f"  (was {row['status_before_confirm']})" if row.get("status_before_confirm") else "")
                 + (f"  (eta {eta / 60:.0f} min)" if n % 25 == 0 else ""))


def row_of(m: Mutant, status: str, **extra) -> dict:
    row = {"id": m.id, "module": m.module, "function": m.function, "line": m.line, "col": m.col,
           "operator": m.operator, "variant": m.variant, "original": m.original,
           "mutated": m.mutated, "edits": m.edits, "status": status, "seconds": 0.0,
           "tests_selected": 0, "killed_by": None}
    row.update(extra)
    return row


def mutant_from_row(r: dict) -> Mutant:
    """What a confirm run needs of a mutant, rebuilt from its result row (the edits are in it)."""
    return Mutant(id=r["id"], module=r["module"], function=r["function"], line=r["line"],
                  col=r["col"], operator=r["operator"], variant=r["variant"], edits=r["edits"],
                  first=r["line"], last=r["line"], original=r["original"], mutated=r["mutated"])


def attempt(ctx: Context, w: Worker, m: Mutant, nodeids, timeout) -> Run | None:
    """Write the mutant, run the tests, restore and verify the file; None when told to stop."""
    original = ctx.texts[m.module]
    orig_bytes = original.encode()
    path = w.src / m.module
    if path.read_bytes() != orig_bytes:
        raise WorkerFault(f"{w.name}: {path} differs from the original before a mutant is written")
    mutated = apply_edits(original, m.edits).encode()
    path.write_bytes(mutated)
    try:
        run = w.pytest(nodeids, timeout=timeout)
    except Stopped:
        run = None
    finally:
        seen = path.read_bytes()
        path.write_bytes(orig_bytes)
    if path.read_bytes() != orig_bytes:
        raise WorkerFault(f"{w.name}: {path} could not be restored")
    if run is None:
        return None
    if seen != mutated:
        raise WorkerFault(f"{w.name}: a test changed {path} while the mutant was in place")
    if w.src_digest() != w.src_digest0:
        raise WorkerFault(f"{w.name}: the files under src/ differ from the original after a run")
    return run


def run_job(ctx: Context, w: Worker, m: Mutant, funcs, kind: str, whole_suite=False) -> dict | None:
    """One mutant -> one result row (None when told to stop). Usually one pytest run. More runs:
    one when test files cannot be imported under the mutant (they are left out); two when the run
    times out (the same tests, unmutated, say whether the limit was right, and the mutant is run
    again if it was not).

    Test functions that fail alone on the unmutated code (the alone-runs) are left out: they need
    another test first, so their failure under a mutant proves nothing. A mutant that survives the
    others is then not a survivor but `unjudged` (status error): a test that was left out may be the
    one that sees it. `whole_suite` (the confirm run) leaves nothing out: the suite passes unmutated
    in its own order, so any failure is the mutant's."""
    sel = ctx.selector
    keep = [i for i in funcs if whole_suite or i not in sel.fails_alone]
    excluded = [] if whole_suite else [sel.funcs[i] for i in funcs if i in sel.fails_alone]
    nodeids = [sel.funcs[i] for i in keep]
    expected = sel.full_seconds(keep)
    factor = ctx.args.timeout_factor
    timeout = max(ctx.args.timeout_min, factor * expected)
    dropped_files: list = []
    spent, run, control, first_limit = 0.0, None, None, None
    while nodeids:
        run = attempt(ctx, w, m, nodeids, timeout)
        if run is None:
            return None
        spent += run.seconds
        if run.timed_out:
            # A loop and a slow run end alike. The same tests unmutated say which: if they need
            # more than the limit allows (a one-time cost the alone-runs did not show, a loaded
            # machine) the limit was wrong and the mutant runs again with one that fits; if they
            # finish well inside it, the mutant is the cause.
            control = w.pytest(nodeids, timeout=4 * timeout)
            spent += control.seconds
            if (control.code == 0 and not control.timed_out and first_limit is None
                    and timeout < factor * control.seconds):
                first_limit, timeout = timeout, factor * control.seconds
                continue
            break
        if run.code in (2, 4):
            # a test file that imports src at module level cannot even be collected under some
            # mutants, and that hides every other test. pytest names one such file per run (exit 4
            # stops at the first), so repeat without the named files until none is named: every
            # pass drops at least one file, so it ends
            broken = collect_errors(run.output, w.dir)
            left = [n for n in nodeids if n.split("::")[0] not in broken]
            if broken and left and len(left) < len(nodeids):
                dropped_files, nodeids = sorted(set(dropped_files) | set(broken)), left
                continue
        break
    extra = {"seconds": round(spent, 2), "tests_selected": len(nodeids), "selection": kind,
             "timeout_s": round(timeout, 1), "expected_s": round(expected, 2), "worker": w.name}
    if first_limit is not None:
        extra["timeout_first_s"] = round(first_limit, 1)  # the limit that was too low
    if dropped_files:
        extra["rerun_without"] = dropped_files  # test files that failed to collect; see README
    if excluded:
        extra["excluded_alone_failing"] = excluded  # test functions that fail alone, unmutated
    if not nodeids:
        return row_of(m, "error", unjudged=True, first_line="unjudged: no selected test function "
                      f"passes when run alone on the unmutated code ({len(excluded)} fail alone: "
                      f"{', '.join(excluded[:3])})", **extra)
    extra["tests_run"] = run.data.get("ran")
    if run.timed_out:
        if control.code != 0 or control.timed_out:
            return row_of(m, "error", first_line=f"timeout not confirmed: the same tests, unmutated, "
                          + ("did not finish in 4 x the limit" if control.timed_out
                             else f"exit with code {control.code}"), output_tail=tail(control.output, 6),
                          **extra)
        return row_of(m, "timeout", control_seconds=round(control.seconds, 1),
                      first_line=f"no result in {timeout:.0f} s; the same tests finish in "
                                 f"{control.seconds:.1f} s unmutated", **extra)
    if run.code == 0:
        if not run.data.get("ran"):
            return row_of(m, "error", first_line="pytest exited 0 but ran no test (all skipped?)",
                          output_tail=tail(run.output), **extra)
        if dropped_files:  # only the collection errors of the dropped files notice this mutant
            return row_of(m, "error", first_line=f"collection-only: {', '.join(dropped_files)} "
                          f"cannot be imported, the other {len(nodeids)} selected test functions "
                          "pass", output_tail=tail(run.output, 4), **extra)
        if excluded:
            return row_of(m, "error", unjudged=True, output_tail=tail(run.output, 4),
                          first_line=f"unjudged: the {len(nodeids)} selected test functions that "
                          f"pass alone did not notice it, but {len(excluded)} that fail alone on "
                          f"the unmutated code were left out ({', '.join(excluded[:3])}); one of "
                          "them may. Run --confirm", **extra)
        return row_of(m, "survived", output_tail=tail(run.output, 4), **extra)
    if run.code == 1:
        failure = run.data.get("first_failure")
        if not failure:
            return row_of(m, "error", first_line="exit 1 but no failing test was recorded",
                          output_tail=tail(run.output), **extra)
        return row_of(m, "killed", killed_by=failure[0], kill_phase=failure[1], **extra)
    return row_of(m, "error", exit_code=run.code, first_line=first_line(run.output),
                  hint=hint(run.output), failed_to_collect=collect_errors(run.output, w.dir),
                  output_tail=tail(run.output), **extra)


def confirm_job(ctx: Context, w: Worker, m: Mutant, funcs, kind: str) -> dict | None:
    """The whole suite, in its own order, against one mutant that the selected tests did not judge."""
    before = ctx.confirm_from[m.id]
    row = run_job(ctx, w, m, funcs, kind, whole_suite=True)
    if row is None:
        return None
    row.update(confirm=row["status"], status_before_confirm=before["status"],
               tests_selected_before=before["tests_selected"], selection_before=before.get("selection"))
    return row


def worker_loop(ctx: Context, w: Worker, jobs: queue.Queue):
    try:
        w.prepare()
        w.src_digest0 = w.src_digest()
        while not STOP.is_set():
            try:
                m, funcs, kind = jobs.get_nowait()
            except queue.Empty:
                break
            try:
                row = (confirm_job if ctx.confirm_from else run_job)(ctx, w, m, funcs, kind)
            except Stopped:
                break
            if row is None:
                break
            ctx.record(row)
    except Stop as error:
        with ctx.lock:
            ctx.faults.append(str(error))
        STOP.set()
        kill_all()
    finally:
        restore_worker(ctx, w)


