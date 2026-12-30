def summarize(rows: dict, extra: dict) -> dict:
    def blank():
        return {"mutants": 0, **{s: 0 for s in STATUSES}}

    by_module, by_operator, total = collections.defaultdict(blank), collections.defaultdict(blank), blank()
    for row in rows.values():
        for bucket in (by_module[row["module"]], by_operator[row["operator"]], total):
            bucket["mutants"] += 1
            bucket[row["status"]] += 1
    for bucket in (*by_module.values(), *by_operator.values(), total):
        bucket["score"] = score(bucket)
    setups = sum(1 for r in rows.values() if r["status"] == "killed" and r.get("kill_phase") != "call")
    count = lambda pred: sum(1 for r in rows.values() if pred(r))  # noqa: E731
    confirm = {
        "survivors_confirmed_by_the_whole_suite": count(lambda r: r["status"] == "survived" and r.get("confirm")),
        "survivors_not_confirmed": count(lambda r: r["status"] == "survived" and not r.get("confirm")),
        "killed_by_the_whole_suite_only": count(lambda r: r["status"] == "killed" and r.get("confirm")),
        "unjudged_not_confirmed": count(lambda r: r.get("unjudged") and not r.get("confirm")),
    }
    return {**extra, "total": total, "killed_outside_the_call_phase": setups, "confirm": confirm,
            "per_module": dict(sorted(by_module.items())),
            "per_operator": dict(sorted(by_operator.items()))}


SELECTION_NOTE = (
    "The selected tests are the test functions that executed the changed line (for a line that "
    "also ran at import time or in a fixture: every test function that executes any line of the "
    "file, plus the tests of the test files named like the module). A test that only CONSUMES a "
    "value built elsewhere (in a fixture, a module constant, a cached helper, a file the code "
    "wrote) executes no line of the module in its own right and is not selected, so a survivor "
    "below may still be killed by the whole suite. Do not classify it before it is confirmed: "
    "`mutate_run.py --confirm` runs the whole suite, in its own order, against every survivor "
    "that is not confirmed yet. Only a confirmed survivor is equivalent or a test gap.")


def survivors_md(rows: dict, texts: dict, summary: dict) -> str:
    survivors = [r for r in rows.values() if r["status"] == "survived"]
    confirmed = sum(1 for r in survivors if r.get("confirm"))
    out = ["# Survivors", "",
           f"{len(survivors)} survivors, {confirmed} confirmed against the whole suite, "
           f"{len(survivors) - confirmed} judged by the selected tests only.", "", SELECTION_NOTE, "",
           "Classify each confirmed survivor as equivalent (the changed program behaves the same: "
           "say why) or a gap (name the behaviour that no test pins). Lines starting with `-` are "
           "the original, `+` the mutant.", ""]
    by_module = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in survivors:
        by_module[r["module"]][r["function"]].append(r)
    for module in sorted(by_module):
        count = sum(len(v) for v in by_module[module].values())
        out += [f"## {module} ({count} survivors)", ""]
        for function in sorted(by_module[module], key=lambda f: by_module[module][f][0]["line"]):
            out += [f"### {function}", ""]
            for r in sorted(by_module[module][function], key=lambda r: (r["line"], r["col"])):
                text = texts[module]
                diff = difflib.unified_diff(text.split("\n"), apply_edits(text, r["edits"]).split("\n"),
                                            f"a/{module}", f"b/{module}", n=3, lineterm="")
                if r.get("confirm"):
                    verdict = (f"CONFIRMED: the whole suite ({r['tests_selected']} test functions, "
                               f"{r.get('tests_run')} items) does not notice it either.")
                else:
                    verdict = (f"NOT CONFIRMED: judged by the {r['tests_selected']} selected test "
                               "functions only (see the note at the top).")
                out += [f"#### {r['id']}", "",
                        f"{r['operator']} / {r['variant']}; {r['tests_selected']} test functions "
                        f"selected ({r.get('selection')}), {r.get('tests_run')} test items ran. {verdict}",
                        ""]
                if r.get("excluded_alone_failing"):
                    out += ["Left out because they fail alone on the unmutated code: "
                            + ", ".join(r["excluded_alone_failing"]), ""]
                out += ["```diff", *diff, "```", "", "Classification: ", ""]
    if not survivors:
        out += ["No survivors.", ""]
    problems = [r for r in rows.values() if r["status"] in ("error", "timeout")]
    if problems:
        out += ["## Errors and timeouts (not kills)", "",
                "A timeout is reported only when the same tests, unmutated, finish well inside the "
                "limit (`control` below); an `unjudged` error is a mutant that survived the tests "
                "that pass alone while others, which fail alone, were left out: confirm it.", ""]
        for r in sorted(problems, key=lambda r: r["id"]):
            why = r.get("hint") or r.get("first_line", "")
            more = f"{r['seconds']:.1f} s, {r['tests_selected']} test functions ({r.get('selection')})"
            if r["status"] == "timeout":
                more += (f"; limit {r['timeout_s']:.0f} s = factor x expected {r['expected_s']:.1f} s"
                         f", control {r['control_seconds']:.1f} s")
                if r.get("timeout_first_s"):
                    more += f"; the first limit, {r['timeout_first_s']:.0f} s, was too low"
            out.append(f"- `{r['id']}` {r['status']} ({more}): {why}"
                       + (f" (first output line: {r['first_line']})" if r.get("hint") else "")
                       + (f"; left out, fail alone: {', '.join(r['excluded_alone_failing'])}"
                          if r.get("excluded_alone_failing") else ""))
        out.append("")
    uncovered = collections.defaultdict(set)
    for r in rows.values():
        if r["status"] == "uncovered":
            uncovered[r["module"]].add(r["line"])
    if uncovered:
        out += ["## Uncovered (not run: no in-process test executes the line)", ""]
        for module in sorted(uncovered):
            out.append(f"- `{module}`: {ranges(sorted(uncovered[module]))}")
        out.append("")
    return "\n".join(out)


