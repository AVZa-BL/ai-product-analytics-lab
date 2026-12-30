import sys
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
path = P / "sections/T38.tpl.md"
text = path.read_text(encoding="utf-8")

def sub(old: str, new: str) -> None:
    global text
    assert text.count(old) == 1, (text.count(old), old[:80])
    text = text.replace(old, new)

# 1. what is sent: the six-week input is larger
sub("The ledger of a draft call is about 70,000 characters for the case's files (the most it may hold is in *The bound*).",
    "The ledger of a draft call is about 70,000 characters for the case's files and about 85,000 for the six-week input (the most it may hold is in *The bound*).")

# 2. run(): refuse a name that is in use
sub("keeps its messages in `NAME.stderr.txt` and adds one line (name, exit status, date) to `runs.txt`, so that a run that fails still leaves its record; the five calls after it are the five runs.",
    "keeps its messages in `NAME.stderr.txt` and adds one line (name, exit status, date) to `runs.txt`, so that a run that fails still leaves its record; the five calls after it are the five runs. It refuses a name that already has a `NAME.stderr.txt` (it prints one line, returns 2 and runs nothing), so that no run can overwrite the record of the run it follows.")
sub("""  name=$1 brief=$2
  shift 2
  analyst-iv-diagnose""", """  name=$1 brief=$2
  shift 2
  test ! -e "$live/$name.stderr.txt" || { echo "run: the name $name was used; give a new name" >&2; return 2; }
  analyst-iv-diagnose""")
sub("Each run needs a name that no earlier run has used. If",
    "Each run needs a name that no earlier run has used, and the name of a rerun goes into the list of Step 4. If")

# 3. Step 4: the list of names, and the text the model wrote is printed escaped
sub("Second, the script below: it reads `diagnosis.json` of each run, and for a run that stopped it says so. Third,",
    "Second, the script below: it reads `diagnosis.json` of each run in its list and for a run that stopped it says so; the list is the five names of Step 3, so add the name of every rerun to it. Third,")
sub("""        print(f"  {item['id']} ({item['section']}): {text}")""",
    """        print(f"  {item['id']} ({item['section']}): {text!r}")""")
sub("""                print(f"    {line}")""", """                print(f"    {line!r}")""")
sub("and, for each dropped sentence, its text and the message of the check, so that the word or frame that made the check refuse it can be read. A run",
    "and, for each dropped sentence, its text and the message of the check, so that the word or frame that made the check refuse it can be read. The text and the messages hold the model's own words, so they are printed with `repr`: a control character in them, an escape sequence for one, shows as `\\x1b` and does not reach the terminal. A run")

# 4. Limits
sub("the example outputs of Steps 3 and 4 are shapes with example numbers, and the Step 4 snippet was run only on a file edited by hand.",
    "the example outputs of Steps 3 and 4 are shapes with example numbers, the function `run` was run only with `--replay` in place of a model, and the Step 4 snippet only on files that a replay wrote or that were edited by hand.")
path.write_text(text, encoding="utf-8")
print("ok")
