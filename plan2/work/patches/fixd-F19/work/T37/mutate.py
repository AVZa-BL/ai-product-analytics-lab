"""Hand-made changes to the README, the root README and a copy of src; each is run through the three checks."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2"
PROJ = SB / "analyst-iv-diagnose"
WS = P / "work/T37/mut"
CHECKS = {name: (P / f"work/T37/checks/{name}.sh").read_text().strip() for name in ("c1", "c2", "c3")}
LABEL = {"c1": "check 1 (imported names)", "c2": "check 2 (methods named)", "c3": "check 3 (root README places)"}
METHODS = ["interrupted time series", "difference in differences", "synthetic control",
           "structural time series (CausalImpact)", "STL and control charts",
           "weekday-matched band with backtest coverage", "step against the weekday baseline",
           "Holm and Benjamini-Hochberg", "annual seasonality and holidays", "tracking and bot audits",
           "break location by install day", "history-based dispersion check", "last-day-shape check",
           "Kaplan-Meier", "rollback, holdout or ramp"]


def fresh():
    if WS.exists():
        shutil.rmtree(WS)
    (WS / "analyst-iv-diagnose").mkdir(parents=True)
    shutil.copy(SB / "README.md", WS / "README.md")
    shutil.copy(PROJ / "README.md", WS / "analyst-iv-diagnose/README.md")
    shutil.copytree(PROJ / "src", WS / "analyst-iv-diagnose/src", ignore=shutil.ignore_patterns("__pycache__"))


def run_checks():
    env = dict(os.environ)
    env["PATH"] = f"{PROJ / '.venv/bin'}:{env['PATH']}"
    out = {}
    for name, script in CHECKS.items():
        r = subprocess.run(["bash", "-e", "-c", script], cwd=WS / "analyst-iv-diagnose", env=env, capture_output=True, text=True)
        out[name] = r.returncode
    return out


def readme(f):
    p = WS / "analyst-iv-diagnose/README.md"
    p.write_text(f(p.read_text()))


def root(f):
    p = WS / "README.md"
    p.write_text(f(p.read_text()))


def src(rel, f):
    p = WS / "analyst-iv-diagnose/src/analyst_iv_diagnose" / rel
    p.write_text(f(p.read_text()))


def sub(old, new, count=1):
    def go(t):
        assert t.count(old) >= 1, old
        return t.replace(old, new, count)
    return go


def drop_line(containing):
    def go(t):
        lines = t.split("\n")
        keep = [ln for ln in lines if containing not in ln]
        assert len(keep) < len(lines), containing
        return "\n".join(keep)
    return go


M = []  # (change, expected check or None, action)
def add(change, expect, action):
    M.append((change, expect, action))

LIST = "analyst_iv.proposers: AnthropicProposer DEFAULT_MODEL Proposer ProposerError ReplayProposer Request Response text_block"
add("README.md: drop `text_block` from the list of names imported from analyst_iv.proposers",
    "c1", lambda: readme(sub(" Response text_block", " Response")))
add("README.md: add a name the code does not import (`Usage`) to the list of analyst_iv.proposers",
    "c1", lambda: readme(sub("Response text_block", "Response text_block Usage")))
add("README.md: write the module of the eight names as analyst_iv.documents",
    "c1", lambda: readme(sub("analyst_iv.proposers: AnthropicProposer", "analyst_iv.documents: AnthropicProposer")))
add("README.md: delete the line `analyst_iv: __version__`",
    "c1", lambda: readme(drop_line("analyst_iv: __version__")))
add("README.md: misspell `ReplayProposer` as `ReplayProposers` in the list",
    "c1", lambda: readme(sub("ReplayProposer Request", "ReplayProposers Request")))
add("README.md: list `__version__` under analyst_iv.proposers instead of analyst_iv",
    "c1", lambda: readme(lambda t: t.replace("analyst_iv: __version__\n", "").replace("analyst_iv.proposers: Anthropic", "analyst_iv.proposers: __version__ Anthropic")))
add("src/report.py: import a tenth name from slice 1 (`from analyst_iv.ledger import Ledger`)",
    "c1", lambda: src("report.py", lambda t: t + "\nfrom analyst_iv.ledger import Ledger as _SliceOneLedger\n"))
add("src/repair.py: stop importing `text_block` from analyst_iv.proposers",
    "c1", lambda: src("repair.py", sub("ProposerError, Request, Response, text_block", "ProposerError, Request, Response")))
add("src/cli.py: a star import from analyst_iv.proposers",
    "c1", lambda: src("cli.py", lambda t: t + "\nfrom analyst_iv.proposers import *\n"))
add("src/cli.py: import a name of a submodule of slice 1 as a name (`from analyst_iv import proposers`)",
    "c1", lambda: src("cli.py", lambda t: t + "\nfrom analyst_iv import proposers\n"))

for m in METHODS:
    add(f"README.md: delete the bullet that names `{m}` from Named and never computed", "c2",
        (lambda m=m: readme(drop_line(m))))

add("README.md: rename the heading `Named and never computed` to `Methods left out`",
    "c2", lambda: readme(sub("## Named and never computed", "## Methods left out")))
add("README.md: move the bullet `Kaplan-Meier` out of Named and never computed into Limits",
    "c2", lambda: readme(lambda t: t.replace("- Kaplan-Meier\n", "", 1).replace("## Limits\n", "## Limits\n\nKaplan-Meier is not computed.\n", 1)))
add("README.md: write `Kaplan-Meier` as `Kaplan Meier`",
    "c2", lambda: readme(sub("- Kaplan-Meier", "- Kaplan Meier")))
add("README.md: write `Holm and Benjamini-Hochberg` in lower case",
    None, lambda: readme(sub("- Holm and Benjamini-Hochberg", "- holm and benjamini-hochberg")))

add("../README.md: delete the table row of analyst-iv-diagnose",
    "c3", lambda: root(drop_line("| [`analyst-iv-diagnose/`]")))
add("../README.md: take the README link of analyst-iv-diagnose out of the sentence that lists the READMEs",
    "c3", lambda: root(sub(", [Specwright](specwright/README.md) and [Analyst-IV Diagnose](analyst-iv-diagnose/README.md) READMEs",
                           " and [Specwright](specwright/README.md) READMEs")))
add("../README.md: delete the clause on analyst-iv-diagnose from the bullet on how the projects depend on each other",
    "c3", lambda: root(sub(" `analyst-iv-diagnose/` builds on `analyst-iv/` only (nine names, listed in its README), which is installed from its folder first.", "")))
add("../README.md: misspell the folder in the table row (`analyst-iv-diagnosis/`)",
    "c3", lambda: root(sub("| [`analyst-iv-diagnose/`](analyst-iv-diagnose/) |", "| [`analyst-iv-diagnosis/`](analyst-iv-diagnosis/) |")))
add("../README.md: write the README link as analyst-iv-diagnose/readme.md",
    "c3", lambda: root(sub("(analyst-iv-diagnose/README.md)", "(analyst-iv-diagnose/readme.md)")))
add("../README.md: say that analyst-iv-diagnose builds on `referee/` instead of `analyst-iv/`",
    "c3", lambda: root(sub("builds on `analyst-iv/` only", "builds on `referee/` only")))
add("../README.md: drop the trailing slash of the link target in the table row",
    "c3", lambda: root(sub("](analyst-iv-diagnose/) |", "](analyst-iv-diagnose) |")))

add("README.md: change the status from `The live run has not happened` to `The live run has happened`",
    None, lambda: readme(sub("**The live run has not happened.**", "**The live run has happened.**")))
add("README.md: change the count of tests in the status line (4,136 to 400)",
    None, lambda: readme(sub("(4,136 tests pass)", "(400 tests pass)")))

only = sys.argv[1:] 
results = []
for change, expect, action in M:
    fresh()
    action()
    codes = run_checks()
    failed = [k for k, v in codes.items() if v != 0]
    caught = bool(failed)
    ok = (failed == [expect]) if expect else (failed == [])
    print(("OK  " if ok else "BAD ") + f"{codes}  {change}")
    results.append({"change": change, "failed": failed, "expected": expect, "ok": ok})
fresh()
base = run_checks()
print("unmutated:", base)
json.dump(results, open(P / "work/T37/mut_results.json", "w"), indent=1)
