import pathlib, shutil, subprocess, sys
T = pathlib.Path(sys.argv[1]); PY = sys.argv[2]
src = (T / "s2/analyst_iv_diagnose/repair.py").read_text()
mutants = {
 "no feedback block":            ("(*request.content, block)", "(*request.content,)"),
 "feedback accumulates":         ("        try:\n            response = proposer.propose(asked)", "        request = asked\n        try:\n            response = proposer.propose(asked)"),
 "feedback from first answer":   ("attempts[-1].response.text, lines", "attempts[0].response.text, lines"),
 "one repair too few":           ("number <= max_repairs:", "number < max_repairs:"),
 "one repair too many":          ("number <= max_repairs:", "number <= max_repairs + 1:"),
 "unrepairable sent back":       ("for problem in problems if problem.repairable", "for problem in problems"),
 "cap 41":                       ("MAX_FEEDBACK_LINES = 40", "MAX_FEEDBACK_LINES = 41"),
 "feedback_sent lost":           ("feedback_sent=lines,", "feedback_sent=(),"),
 "no discard message":           ("            raise ProposerError(\n                f\"repair round", "            raise\n            raise ProposerError(\n                f\"repair round"),
 "structure error returned":     ("        if isinstance(answer, AnswerError):", "        if False:"),
 "bug taken for bad answer":    ("        except AnswerError as error:\n            answer = error", "        except Exception as error:\n            answer = AnswerError([str(error)])"),
 "first violation only":         ("for violation in error.violations\n            )", "for violation in error.violations[:1]\n            )"),
 "schema problem not repairable":("problems = tuple(\n                Problem(code=\"SCHEMA\", where=\"answer\", message=violation)", "problems = tuple(\n                Problem(code=\"SCHEMA\", where=\"answer\", message=violation, repairable=False)"),
}
killed = 0
for name, (old, new) in mutants.items():
    if old not in src:
        print("NOT APPLICABLE:", name); continue
    d = T / "mut" / "s2"; shutil.rmtree(T / "mut", ignore_errors=True)
    shutil.copytree(T / "s2", d)
    (d / "analyst_iv_diagnose/repair.py").write_text(src.replace(old, new, 1))
    r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", str(T / "tests/test_repair.py")],
                       env={"PYTHONPATH": str(d), "PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    ok = r.returncode != 0
    killed += ok
    print(("KILLED   " if ok else "SURVIVED ") + name)
print(f"{killed}/{len(mutants)} killed")
