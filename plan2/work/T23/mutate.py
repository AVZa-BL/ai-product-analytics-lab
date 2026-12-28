"""Hand-made mutations of verify_gates.py and verify_reasons.py, each run on a private copy.

Usage: python mutate.py [start [stop]]  -- writes mutations.partial.json next to this file.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
COPY = HERE / "copy"
SB = HERE.parent.parent / "sandbox2" / "analyst-iv-diagnose"
SRC = COPY / "src" / "analyst_iv_diagnose"
GATES = "verify_gates.py"
REASONS = "verify_reasons.py"
TESTS = ["tests/test_verify_gates.py", "tests/test_verify_reasons.py", "tests/test_rules.py"]

M = [
    # ---- D7
    (GATES, 'check.state == "failed"]\n    if not failed:', 'check.state != "passed"]\n    if not failed:',
     "D7 reads a check that could not run as a failed one"),
    (GATES, 'if sentence.cause_kind != "instrumentation" or not only_the_definition:', 'if sentence.cause_kind != "instrumentation":',
     "D7 keeps an instrumentation hypothesis open after any failed check"),
    (GATES, 'if sentence.cause_kind != "instrumentation" or not only_the_definition:', "if True:",
     "D7 closes every hypothesis, instrumentation included"),
    (GATES, 'all(c.name == "definition_or_tracking_change" for c in failed)', 'any(c.name == "definition_or_tracking_change" for c in failed)',
     "D7 keeps instrumentation open when the changed definition is one of several failures"),
    (GATES, "if sentence.action in _PRODUCT_ACTIONS:\n        return [(\"D7\"", "if sentence.action == \"run_check\":\n        return [(\"D7\"",
     "D7 refuses only the typed product action"),
    (GATES, "if mends and not checks.intersection(mends):", "if not checks.intersection(mends):",
     "D7 asks for a failed check's citation when none failed for that action"),
    (GATES, "mends = [check.name for check in failed if check.action == sentence.action]", "mends = [check.name for check in failed]",
     "D7 accepts the citation of any failed check for a mending action"),
    (GATES, "if sentence.action in _MENDING_ACTIONS:", "if False:",
     "D7 never asks the mending action to cite the failed check"),
    # ---- D8
    (GATES, 'view.position != "beyond_all" or view.n < N_MIN', 'view.position == "within" or view.n < N_MIN',
     "D8 lets the edge of the range explain"),
    (GATES, 'view.position != "beyond_all" or view.n < N_MIN', 'view.position != "beyond_all"',
     "D8 drops the n >= n_min part"),
    (GATES, 'view.position != "beyond_all" or view.n < N_MIN', 'view.n < N_MIN',
     "D8 drops the position part"),
    (GATES, 'view.position != "beyond_all" or view.n < N_MIN', 'view.position != "beyond_all" or view.n <= N_MIN',
     "D8 boundary: n equal to n_min refused"),
    (GATES, 'view.position != "beyond_all" or view.n < N_MIN', 'view.position != "beyond_all" or view.n < N_MIN - 1',
     "D8 boundary: n one below n_min accepted"),
    (GATES, 'if sentence.kind == "coincides":\n        label = "coincides sentence"', 'if False:\n        label = "coincides sentence"',
     "D8 does not gate a coincides sentence"),
    (GATES, 'if sentence.kind == "hypothesis":\n        label = "hypothesis"', 'if False:\n        label = "hypothesis"',
     "D8 does not gate a hypothesis"),
    (GATES, "(view.p_min is None or view.p_min > P_MIN_ACT)", "(view.p_min is None or view.p_min >= P_MIN_ACT)",
     "D8 boundary: a product action at p_min_act refused"),
    (GATES, "(view.p_min is None or view.p_min > P_MIN_ACT)", "(view.p_min is not None and view.p_min > P_MIN_ACT)",
     "D8 accepts a product action whose p_min no entry says"),
    (GATES, 'if label == "product action" and', 'if label == "hypothesis" and',
     "D8 reads p_min_act for a hypothesis instead of a product action"),
    (GATES, "far = view.p_min is not None and view.p_min > P_REFERENCE", "far = view.p_min is not None and view.p_min >= P_REFERENCE",
     "D8 boundary: p_min at 5% asks for data"),
    (GATES, "far = view.p_min is not None and view.p_min > P_REFERENCE", "far = view.p_min is None or view.p_min > P_REFERENCE",
     "D8 treats an unread p_min as above 5%"),
    (GATES, "if not (view.n < N_MIN or far or checks & unread):", "if not (far or checks & unread):",
     "D8 provide_data drops the short history"),
    (GATES, "if not (view.n < N_MIN or far or checks & unread):", "if not (view.n < N_MIN or far or checks):",
     "D8 provide_data accepts any cited check"),
    (GATES, "if not (view.n < N_MIN or far or checks & unread):", "if not (view.n < N_MIN or far):",
     "D8 provide_data ignores a cited check that could not run"),
    (GATES, 'unread = {c.name for c in gates.checks if c.state == "not_checkable"}', "unread = set()",
     "D8 provide_data reads no check as unable to run"),
    # ---- D18
    (GATES, 'gates.premise_state != "read"', 'gates.premise_state == "no brief"',
     "D18 lets a premise sentence stand on a brief that was not read"),
    (GATES, 'if premise and sentence.section != "premise":', 'if False:',
     "D18 lets any section cite a premise entry"),
    (GATES, "if (stat.startswith(_HEADLINE_STATS) and not is_headline)\n            or (stat.startswith(_OTHER_STATS) and is_headline)", "if (stat.startswith(_OTHER_STATS) and is_headline)",
     "D18 does not read the size and direction against the headline"),
    (GATES, "if (stat.startswith(_HEADLINE_STATS) and not is_headline)\n            or (stat.startswith(_OTHER_STATS) and is_headline)", "if (stat.startswith(_HEADLINE_STATS) and not is_headline)",
     "D18 does not read the other metric's entries against the other metric"),
    (GATES, 'if keys["win"] == "W1" and keys["seg"] == "all":', 'if keys["win"] == "W0" and keys["seg"] == "all":',
     "D18 reads the headline from the base window's range"),
    # ---- D15 placement
    (REASONS, "not (hypothesis or investigation)", "not hypothesis",
     "placement refuses the split_by investigation's check"),
    (REASONS, "not (hypothesis or investigation)", "not investigation",
     "placement refuses a hypothesis's check"),
    (REASONS, 'and (sentence.check or "").startswith("split_by ")', "",
     "placement lets any check stand in an investigate description"),
    (REASONS, "if sentence.predicts is not None and not hypothesis:", "if False:",
     "placement lets predicts stand anywhere"),
    (REASONS, "not hypothesis and sentence.action is None:", "not hypothesis:",
     "placement refuses a cause kind in an action"),
    (REASONS, "if sentence.cause_kind is not None and not hypothesis and sentence.action is None:", "if False:",
     "placement lets cause_kind stand anywhere"),
    # ---- D15 shape
    (REASONS, "if sentence.check is None:\n        lines.append", "if False:\n        lines.append",
     "D15 a hypothesis needs no check"),
    (REASONS, "elif verb in PRODUCT_CHECKS:", "elif False:",
     "D15 lets a product test stand as a reason's check"),
    (REASONS, 'where = "reasons" if sentence.section == "reasons" else "an investigation"', 'where = "reasons"',
     "D15 names an investigation's product test as one in reasons"),
    (REASONS, "if sentence.cause_kind is None:\n        return", "if False:\n        return",
     "D15 a hypothesis needs no cause kind"),
    (REASONS, "sentence.predicts not in row.predicts", "sentence.predicts in row.predicts",
     "D15 predicts read against the wrong side of the table"),
    (REASONS, "if sentence.predicts is not None and sentence.predicts not in row.predicts:", "if False:",
     "D15 any predicts for any cause kind"),
    (REASONS, "if sentence.check and verb not in PRODUCT_CHECKS and not _investigates(row, verb, source):", "if False:",
     "D15 any investigation for any cause kind"),
    (REASONS, '(verb == "split_by" and row.split_by)', '(verb == "split_by")',
     "D15 splits every cause kind"),
    (REASONS, '(verb == "break_location_by_age" and row.break_location_by_age)', '(verb == "break_location_by_age")',
     "D15 break location for every cause kind"),
    (REASONS, '(verb == "read_source" and source in row.read_sources)', '(verb == "read_source")',
     "D15 any source for any cause kind"),
    (REASONS, '(verb == "instrumentation_audit" and source in row.audit_sources)', '(verb == "instrumentation_audit")',
     "D15 audits any source"),
    (REASONS, 'return [("D15", "acquisition declares no event")] if sentence.event else []', "return []",
     "D15 lets an acquisition declare an event"),
    (REASONS, "cause_kind_of(event) == \"instrumentation\" or admits_instrumentation(event)", "cause_kind_of(event) == \"instrumentation\"",
     "D15 an SDK in the text admits nothing"),
    (REASONS, "cause_kind_of(event) == \"instrumentation\" or admits_instrumentation(event)", "admits_instrumentation(event)",
     "D15 a tracking change admits nothing"),
    (REASONS, "admitted = event is not None and (", "admitted = event is None or (",
     "D15 an instrumentation hypothesis with no event is admitted"),
    (REASONS, "if sentence.event is None:\n        return", "if False:\n        return",
     "D15 a cause kind that declares an event may declare none"),
    (REASONS, "if event is not None and cause_kind_of(event) != cause:", "if False:",
     "D15 an event of another cause kind"),
    (REASONS, 'found[keys["ev"]] = _Logged(kind=cast(EventKind, fields[2]), text=fields[-1])', 'found[keys["ev"]] = _Logged(kind=cast(EventKind, fields[2]), text=fields[0])',
     "log reads the event's text from the first field"),
    (REASONS, "sentence.action in (None, \"investigate\")", "sentence.action is None",
     "D15 does not read an investigation as a reason"),
    # ---- D16
    (REASONS, "if action not in gates.actions:", "if False:",
     "D16 takes an action that the gates do not allow"),
    (REASONS, "(sentence.cause_kind or sentence.expect)", "(sentence.cause_kind)",
     "D16 lets a plain action carry an expectation"),
    (REASONS, "(sentence.cause_kind or sentence.expect)", "(sentence.expect)",
     "D16 lets a plain action carry a cause kind"),
    (REASONS, '_PLAIN_ACTIONS: Final = ("provide_data", "rerun_when_complete", "fix_tracking", "monitor")', '_PLAIN_ACTIONS: Final = ("provide_data", "rerun_when_complete", "fix_tracking")',
     "D16 monitor takes a cause kind"),
    (REASONS, 'if sentence.kind != "describes" or sentence.cause_kind or sentence.predicts:', 'if sentence.cause_kind or sentence.predicts:',
     "D16 a split_by investigation may be a hypothesis"),
    (REASONS, 'if sentence.kind != "describes" or sentence.cause_kind or sentence.predicts:', 'if sentence.kind != "describes" or sentence.predicts:',
     "D16 a split_by investigation may carry a cause kind"),
    (REASONS, 'if sentence.kind != "describes" or sentence.cause_kind or sentence.predicts:', 'if sentence.kind != "describes" or sentence.cause_kind:',
     "D16 a split_by investigation may carry a prediction"),
    (REASONS, 'elif sentence.kind != "hypothesis":\n            said = "an investigation', 'elif False:\n            said = "an investigation',
     "D16 an investigation that is no split_by may be a description"),
    (REASONS, 'check.name == "definition_or_tracking_change" and check.state == "failed"', 'check.name == "definition_or_tracking_change"',
     "D16 reads a changed definition that did not fail"),
    (REASONS, 'if changed and verb not in ("instrumentation_audit", "read_source"):', "if False:",
     "D16 any investigation after a changed definition"),
    (REASONS, 'verb not in ("instrumentation_audit", "read_source")', 'verb not in ("instrumentation_audit",)',
     "D16 no read_source after a changed definition"),
    (REASONS, 'if action == "investigate":\n        verb', 'if action == "monitor":\n        verb',
     "D16 reads no investigation"),
    # ---- added after the first run
    (GATES, "Problem(code=code, where=sentence.id, message=message)", 'Problem(code=code, where="S1", message=message)',
     "the problem names the first sentence whatever sentence has it"),
    (GATES, 'if sentence.kind == "hypothesis":\n        only_the_definition', 'if True:\n        only_the_definition',
     "D7 refuses every sentence after a failed check"),
    (GATES, "if entry is not None and family_of(entry.location) is not None:", "if entry is not None:",
     "a cited paragraph of the brief is read as a computed entry"),
    (GATES, "if entry is not None and family_of(entry.location) is not None:", "if family_of(entry.location) is not None:",
     "a cited id that no entry holds is read"),
    (REASONS, "Problem(code=code, where=sentence.id, message=message)", 'Problem(code=code, where="S1", message=message)',
     "the problem names the first sentence whatever sentence has it"),
    (REASONS, "a dropped sentence leaves unmet. No event has a gate yet, so no condition can fail.\"\"\"\n    return ()",
     "a dropped sentence leaves unmet. No event has a gate yet, so no condition can fail.\"\"\"\n    return (Problem(code=\"D13\", where=\"S1\", message=\"x\"),)",
     "the conditions of an event give a problem before any event has a gate"),
]


def run(old_new_file):
    file, old, new, _ = old_new_file
    path = SRC / file
    text = path.read_text()
    assert text.count(old) == 1, (file, old, text.count(old))
    path.write_text(text.replace(old, new))
    try:
        env = {
            "PATH": "/usr/bin:/bin",
            "PYTHONPATH": f"{COPY / 'src'}:{COPY}",
            "PYTEST_ADDOPTS": "-p no:cacheprovider",
        }
        done = subprocess.run(
            [str(SB / ".venv/bin/python"), "-m", "pytest", *TESTS, "-q", "-x", "--tb=no", "-rf"],
            cwd=COPY,
            capture_output=True,
            text=True,
            env=env,
        )
    finally:
        path.write_text(text)
    failed = re.findall(r"^FAILED (\S+)", done.stdout, re.MULTILINE)
    return failed[0] if failed else None, done.stdout.strip().splitlines()[-1]


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    stop = int(sys.argv[2]) if len(sys.argv) > 2 else len(M)
    out = HERE / "mutations.partial.json"
    results = json.loads(out.read_text()) if out.exists() and start else {}
    for index in range(start, stop):
        if index == 28:
            continue  # its code was removed as an equivalent change
        caught_by, tail = run(M[index])
        results[str(index)] = {
            "change": f"{M[index][0]}: {M[index][3]}",
            "caught_by": caught_by,
            "caught": caught_by is not None,
            "tail": tail,
        }
        out.write_text(json.dumps(results, indent=1))
        print(index, "caught" if caught_by else "NOT CAUGHT", M[index][3], "|", caught_by, flush=True)


main()
