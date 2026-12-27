"""Hand-made changes, one at a time, on a private copy of the scratch tree; the real outcome is recorded."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = HERE / "tree"          # pristine (T09 state: report.py is the block of the section)
MUT = HERE / "mut"            # private copy that is mutated and restored
PY = HERE.parent.parent.parent / "baseline2/venv/bin/python"
OUT = HERE / "results.json"

FENCE = "src/analyst_iv_diagnose/fence.py"
REPAIR = "src/analyst_iv_diagnose/repair.py"
REPORT = "src/analyst_iv_diagnose/report.py"
PROBLEMS = "src/analyst_iv_diagnose/problems.py"
LEDGER = "src/analyst_iv_diagnose/ledger.py"
BLANKS = "tests/blanks.py"

T_FENCE = ["tests/test_fence.py", "tests/test_repair.py", "tests/test_report.py"]
T_REPAIR = ["tests/test_repair.py", "tests/test_report.py"]
T_REPORT = ["tests/test_report.py"]

M = []  # (file, old, new, description, tests)
def m(file, old, new, desc, tests):
    M.append((file, old, new, desc, tests))

# ---------------------------------------------------------------- fence.py
m(FENCE, r'_NOT_TEXT = re.compile(r"[\ud800-\udfff]")', r'_NOT_TEXT = re.compile(r"[\ud801-\udfff]")',
  "fence: the first surrogate, U+D800, is not replaced", T_FENCE)
m(FENCE, r'_NOT_TEXT = re.compile(r"[\ud800-\udfff]")', r'_NOT_TEXT = re.compile(r"[\ud800-\udffe]")',
  "fence: the last surrogate, U+DFFF, is not replaced", T_FENCE)
m(FENCE, 'text = _NOT_TEXT.sub("\\ufffd", text)', 'text = _NOT_TEXT.sub("", text)',
  "fence: a surrogate is deleted, not replaced by U+FFFD", T_FENCE)
m(FENCE, '    text = _NOT_TEXT.sub("\\ufffd", text)\n    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()',
  '    digest = hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()\n    text = _NOT_TEXT.sub("\\ufffd", text)',
  "fence: the digest is taken before the surrogates are replaced", T_FENCE)
m(FENCE, '    text = _NOT_TEXT.sub("\\ufffd", text)\n    digest', '    digest',
  "fence: a surrogate is left in the text", T_FENCE)
m(FENCE, "hashlib.sha256(text.encode", "hashlib.sha1(text.encode",
  "fence: the digest is a SHA-1, not a SHA-256", T_FENCE)
m(FENCE, 'closing = f"<<<END DATA sha256={digest}>>>"', 'closing = "<<<END DATA>>>"',
  "fence: the end marker carries no digest", T_FENCE)
m(FENCE, 'opening = f"<<<DATA name={json.dumps(name)} sha256={digest}>>>"',
  'opening = f\'<<<DATA name="{name}" sha256={digest}>>>\'',
  "fence: the name is put between quotes as it is, not as a JSON string", T_FENCE)
m(FENCE, 'opening = f"<<<DATA name={json.dumps(name)} sha256={digest}>>>"',
  'opening = f"<<<DATA name={json.dumps(name, ensure_ascii=False)} sha256={digest}>>>"',
  "fence: the name keeps its non-ASCII characters (and a lone surrogate) as they are", T_FENCE)
m(FENCE, 'return f"{opening}\\n{text}\\n{closing}"', 'return f"{opening}\\n{text.strip()}\\n{closing}"',
  "fence: the blank edges of the text are cut", T_FENCE)
m(FENCE, 'return f"{opening}\\n{text}\\n{closing}"', 'return f"{opening}{text}\\n{closing}"',
  "fence: no line break between the opening marker and the text", T_FENCE)
m(FENCE, 'opening = f"<<<DATA name={json.dumps(name)} sha256={digest}>>>"',
  'opening = f"<<<DATA name={json.dumps(name)} sha256={digest[:-1]}>>>"',
  "fence: the opening marker carries a digest one character short", T_FENCE)
m(FENCE, 'lines = "\\n".join(problems)', 'lines = " ".join(problems)',
  "feedback_block: the problem lines are joined by spaces, not line breaks", T_FENCE)
m(FENCE, '''        f"{fence('previous answer', previous_text)}\\n\\n"
        f"{fence('problems', lines)}\\n\\n"''',
  '''        f"{fence('problems', lines)}\\n\\n"
        f"{fence('previous answer', previous_text)}\\n\\n"''',
  "feedback_block: the problems come before the previous answer", T_FENCE)
m(FENCE, '''f"{fence('problems', lines)}\\n\\n"''', '''f"{lines}\\n\\n"''',
  "feedback_block: the problem lines are not fenced", T_FENCE)
m(FENCE, '''f"{fence('previous answer', previous_text)}\\n\\n"''', '''f"{previous_text}\\n\\n"''',
  "feedback_block: the previous answer is not fenced", T_FENCE)
m(FENCE, '''fence('previous answer', previous_text)''', '''fence('problems', previous_text)''',
  "feedback_block: the previous answer is named like the problems", T_FENCE)
m(FENCE, '''        "Fix every problem listed and return the complete corrected answer as the JSON object "
        "only, not a patch. Keep what was right."
''', '''        "Fix every problem listed."
''', "feedback_block: the instruction to return the whole corrected answer is cut to one sentence", T_FENCE)
m(FENCE, '''the END marker that carries the same sha256 as its opening marker."''',
  '''the END marker."''',
  "DATA_HANDLING: the rule that the end marker must carry the digest of the opening one is left out", T_FENCE)

# ---------------------------------------------------------------- repair.py
m(REPAIR, "DEFAULT_MAX_REPAIRS = 2 ", "DEFAULT_MAX_REPAIRS = 1 ", "repair: one repair is allowed by default", T_REPAIR)
m(REPAIR, "DEFAULT_MAX_REPAIRS = 2 ", "DEFAULT_MAX_REPAIRS = 3 ", "repair: three repairs are allowed by default", T_REPAIR)
m(REPAIR, "MAX_FEEDBACK_LINES = 40", "MAX_FEEDBACK_LINES = 41", "repair: 41 problem lines go back before the cut", T_REPAIR)
m(REPAIR, "MAX_FEEDBACK_LINES = 40", "MAX_FEEDBACK_LINES = 39", "repair: 39 problem lines go back before the cut", T_REPAIR)
m(REPAIR, "if len(lines) > MAX_FEEDBACK_LINES:", "if len(lines) >= MAX_FEEDBACK_LINES:",
  "_feedback_lines: a list of exactly 40 lines is cut as well", T_REPAIR)
m(REPAIR, "more = len(lines) - MAX_FEEDBACK_LINES", "more = len(lines) - MAX_FEEDBACK_LINES + 1",
  "_feedback_lines: the count of the lines cut is one too high", T_REPAIR)
m(REPAIR, "lines[MAX_FEEDBACK_LINES:] = [", "lines[MAX_FEEDBACK_LINES + 1:] = [",
  "_feedback_lines: the cut line is put after the 41st line, not the 40th", T_REPAIR)
m(REPAIR, "lines = [problem.line() for problem in problems if problem.repairable]",
  "lines = [problem.line() for problem in problems]",
  "_feedback_lines: a problem the model cannot fix is sent back too", T_REPAIR)
m(REPAIR, "lines = [problem.line() for problem in problems if problem.repairable]",
  "lines = [problem.line() for problem in problems if not problem.repairable]",
  "_feedback_lines: only the problems the model cannot fix are sent back", T_REPAIR)
m(REPAIR, "if lines and number <= max_repairs:", "if lines and number < max_repairs:",
  "run_with_repairs: one repair fewer than allowed is asked for", T_REPAIR)
m(REPAIR, "if lines and number <= max_repairs:", "if lines and number <= max_repairs + 1:",
  "run_with_repairs: one repair more than allowed is asked for", T_REPAIR)
m(REPAIR, "if lines and number <= max_repairs:", "if number <= max_repairs:",
  "run_with_repairs: the answer is asked for again whether or not a problem was sent back", T_REPAIR)
m(REPAIR, "asked = _with_feedback(request, attempts[-1].response.text, lines) if attempts else request",
  "asked = _with_feedback(request, attempts[0].response.text, lines) if attempts else request",
  "run_with_repairs: a repair carries the first answer, not the last", T_REPAIR)
m(REPAIR, "asked = _with_feedback(request, attempts[-1].response.text, lines) if attempts else request",
  "asked = _with_feedback(asked, attempts[-1].response.text, lines) if attempts else request",
  "run_with_repairs: each repair adds its block to the request of the one before", T_REPAIR)
m(REPAIR, "return replace(request, content=(*request.content, block))",
  "return replace(request, content=(block,))",
  "_with_feedback: the repair block replaces the content of the request", T_REPAIR)
m(REPAIR, "return replace(request, content=(*request.content, block))",
  "return replace(request, content=(block, *request.content))",
  "_with_feedback: the repair block comes before the content of the request", T_REPAIR)
m(REPAIR, "return replace(request, content=(*request.content, block))",
  "return replace(request, content=(*request.content, block), system=request.system + block['text'])",
  "_with_feedback: the repair block is added to the system prompt as well", T_REPAIR)
m(REPAIR, "            feedback_sent=lines,\n", "            feedback_sent=(),\n",
  "run_with_repairs: an attempt records no feedback sent", T_REPAIR)
m(REPAIR, "            problems=problems,\n            feedback_sent=lines,",
  "            problems=tuple(p for p in problems if p.repairable),\n            feedback_sent=lines,",
  "run_with_repairs: an attempt records only the problems the model can fix", T_REPAIR)
m(REPAIR, "            number=number,\n", "            number=number - 1,\n",
  "run_with_repairs: attempts are numbered from 0", T_REPAIR)
m(REPAIR, "        if on_attempt is not None:\n            on_attempt(attempt)\n", "",
  "run_with_repairs: on_attempt is never called", T_REPAIR)
m(REPAIR, "            if not attempts:\n                raise\n            raise ProposerError(",
  "            raise ProposerError(",
  "run_with_repairs: a failure of the first call is reported as a failed repair round", T_REPAIR)
m(REPAIR, "f\"repair round {number - 1} failed after {len(attempts)} completed attempt(s), \"",
  "f\"repair round {number} failed after {len(attempts)} completed attempt(s), \"",
  "run_with_repairs: the failed round is numbered one too high", T_REPAIR)
m(REPAIR, "f\"repair round {number - 1} failed after {len(attempts)} completed attempt(s), \"",
  "f\"repair round {number - 1} failed after {number} completed attempt(s), \"",
  "run_with_repairs: the count of completed attempts is one too high", T_REPAIR)
m(REPAIR, "            ) from error\n", "            )\n",
  "run_with_repairs: the failure of the proposer is not chained to the error that is raised", T_REPAIR)
m(REPAIR, "        except AnswerError as error:\n            answer = error",
  "        except Exception as error:\n            answer = error",
  "run_with_repairs: any exception of the parser is taken for a bad answer", T_REPAIR)
m(REPAIR, "                for violation in error.violations\n", "                for violation in error.violations[:1]\n",
  "run_with_repairs: only the first violation of a bad answer is sent back", T_REPAIR)
m(REPAIR, 'Problem(code="SCHEMA", where="answer", message=violation)', 'Problem(code="MAP", where="answer", message=violation)',
  "run_with_repairs: a violation of the structure has the code MAP, not SCHEMA", T_REPAIR)
m(REPAIR, 'Problem(code="SCHEMA", where="answer", message=violation)', 'Problem(code="SCHEMA", where="answer", message=violation, repairable=False)',
  "run_with_repairs: a violation of the structure is not repairable", T_REPAIR)
m(REPAIR, "        if isinstance(answer, AnswerError):\n            raise ProposerError(",
  "        if False:\n            raise ProposerError(",
  "run_with_repairs: an answer with the wrong structure after the last attempt is returned, not refused", T_REPAIR)
m(REPAIR, 'f"the model\'s {request.stage} answer still has the wrong structure after {number} "',
  'f"the model\'s {request.stage} answer still has the wrong structure after {number - 1} "',
  "run_with_repairs: the refusal counts one attempt too few", T_REPAIR)
m(REPAIR, "log = AttemptLog(stage=request.stage, attempts=tuple(attempts))",
  'log = AttemptLog(stage="draft", attempts=tuple(attempts))',
  "run_with_repairs: the log names the stage draft whatever the request asked", T_REPAIR)
m(REPAIR, "log = AttemptLog(stage=request.stage, attempts=tuple(attempts))",
  "log = AttemptLog(stage=request.stage, attempts=tuple(attempts[-1:]))",
  "run_with_repairs: the log holds only the last attempt", T_REPAIR)
m(REPAIR, "return RepairResult(parsed=answer, problems=problems, log=log)",
  "return RepairResult(parsed=answer, problems=(), log=log)",
  "run_with_repairs: the result holds no problem", T_REPAIR)
m(REPAIR, "            problems = tuple(check(answer))", "            problems = ()",
  "run_with_repairs: the check is never run", T_REPAIR)
m(REPAIR, "    max_repairs: int = DEFAULT_MAX_REPAIRS,", "    max_repairs: int = 0,",
  "run_with_repairs: the default of max_repairs is 0 (a literal)", T_REPAIR)
m(REPAIR, "@dataclass(frozen=True, kw_only=True)\nclass Attempt:", "@dataclass(kw_only=True)\nclass Attempt:",
  "Attempt: not frozen", T_REPAIR)
m(REPAIR, "    block = text_block(feedback_block(previous_text, lines))", "    block = text_block(feedback_block(previous_text, lines[:1]))",
  "_with_feedback: only the first problem line is put in the block", T_REPAIR)
m(REPAIR, "    block = text_block(feedback_block(previous_text, lines))", "    block = text_block(previous_text)",
  "_with_feedback: the block is the previous answer, with no problem line and no fence", T_REPAIR)

# ---------------------------------------------------------------- problems.py and ledger.py: what test_repair.py pins
m(PROBLEMS, 'return one_line(f"[{self.code}] {self.where}: {self.message}")', 'return f"[{self.code}] {self.where}: {self.message}"',
  "problems.Problem.line: the line is not made one line (written in T04)", T_REPAIR)
m(PROBLEMS, 'return one_line(f"{self.path}: {self.text}")', 'return f"{self.path}: {self.text}"',
  "problems.Question.line: the line is not made one line (written in T04)", T_REPAIR)
m(LEDGER, 'return " ".join(text.splitlines())', 'return " ".join(text.split("\\n"))',
  "ledger.one_line: only the line feed breaks a line, not the other breaks str.splitlines knows (written in T02)", T_REPAIR)

# ---------------------------------------------------------------- report.py: the attempt lines and the attempts of the JSON
m(REPORT, 'return f"{log.stage} attempt {attempt.number}: {outcome}"', 'return f"{attempt.response.model} attempt {attempt.number}: {outcome}"',
  "_attempt_line: the line names the model, not the stage", T_REPORT)
m(REPORT, 'return f"{log.stage} attempt {attempt.number}: {outcome}"', 'return f"{log.stage} attempt {attempt.number - 1}: {outcome}"',
  "_attempt_line: attempts are counted from 0", T_REPORT)
m(REPORT, "    found = len(attempt.problems)\n", "    found = len(attempt.feedback_sent)\n",
  "_attempt_line: the problems counted are the lines sent back", T_REPORT)
m(REPORT, 'outcome = f"{found} problem(s) to repair" if found else "no problems"', 'outcome = "problem(s) to repair" if found else "no problems"',
  "_attempt_line: the number of problems is not named", T_REPORT)
m(REPORT, '            "stage": log.stage,\n', '            "task": log.stage,\n',
  "_attempts_json: the stage is written under the key task", T_REPORT)
m(REPORT, '            "stage": log.stage,\n', "",
  "_attempts_json: the stage is left out", T_REPORT)
m(REPORT, '                    "model": a.response.model,\n', "",
  "_attempts_json: the model is left out", T_REPORT)
m(REPORT, '                    "answer": a.response.text,\n', "",
  "_attempts_json: the raw answer is left out", T_REPORT)
m(REPORT, '"problems": [problem.line() for problem in a.problems],', '"problems": [problem.message for problem in a.problems],',
  "_attempts_json: a problem is written as its message, not as the line it gave", T_REPORT)
m(REPORT, '                    "feedback_sent": list(a.feedback_sent),\n', "",
  "_attempts_json: the feedback sent is left out", T_REPORT)
m(REPORT, '                    "problems": [problem.line() for problem in a.problems],\n                    "feedback_sent": list(a.feedback_sent),',
  '                    "problems": list(a.feedback_sent),\n                    "feedback_sent": [problem.line() for problem in a.problems],',
  "_attempts_json: the problems and the feedback sent change places", T_REPORT)

# ---------------------------------------------------------------- tests/blanks.py: the helper's table
m(BLANKS, "    (0x00AD, 0x00AD),  # soft hyphen\n", "", "blanks: the soft hyphen is not in the table", T_REPORT)
m(BLANKS, "    (0xE0000, 0xE0FFF),  # tags and variation selectors supplement\n", "", "blanks: the tags range is not in the table", T_REPORT)
m(BLANKS, "(0x00AD, 0x00AD)", "(0x00AE, 0x00AE)", "blanks: the first range starts at a printed character (the registered sign)", T_REPORT)
m(BLANKS, 'BRAILLE_BLANK = "\\N{BRAILLE PATTERN BLANK}"', 'BRAILLE_BLANK = "\\N{BRAILLE PATTERN DOTS-1}"',
  "blanks: the Braille blank is a Braille letter", T_REPORT)


def run_tests(tests):
    env = dict(os.environ, PYTHONPATH="src", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([str(PY), "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", *tests],
                       cwd=MUT, env=env, capture_output=True, text=True, timeout=600)
    out = p.stdout + p.stderr
    if p.returncode == 0:
        return None, out
    for line in out.splitlines():
        if line.startswith(("FAILED ", "ERROR ")):
            tid = line.split(" ", 1)[1].split(" - ")[0]
            return tid.split("::", 1)[-1], out
    return f"(exit {p.returncode}) " + out.splitlines()[-1], out


def main():
    only = sys.argv[1:]
    if MUT.exists():
        shutil.rmtree(MUT)
    shutil.copytree(TREE, MUT)
    results = json.loads(OUT.read_text()) if OUT.exists() and only else []
    done = {r["change"] for r in results}
    for i, (file, old, new, desc, tests) in enumerate(M):
        if only and not any(o in desc for o in only):
            continue
        src = (TREE / file).read_text()
        if src.count(old) != 1:
            print(f"SKIP #{i} {desc}: old text found {src.count(old)} times"); continue
        (MUT / file).write_text(src.replace(old, new))
        try:
            caught_by, out = run_tests(tests)
        finally:
            (MUT / file).write_text(src)
        rec = {"change": desc, "caught_by": caught_by or "", "caught": caught_by is not None, "file": file}
        results = [r for r in results if r["change"] != desc] + [rec]
        print(f"#{i:02d} {'caught' if rec['caught'] else 'SURVIVED'} {desc} -> {caught_by}", flush=True)
        OUT.write_text(json.dumps(results, indent=1))

main()
