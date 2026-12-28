"""G6 (b), evidence only (nothing in the sandbox changes): mutants of the order rule (condition 7) of
verify_reasons, run on the scratch copy with tests/test_gate_seeds.py present and then absent."""
import os, re, subprocess, sys
from pathlib import Path
HERE = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixb-G6")
COPY = HERE / "copy"
PY = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python"
F = COPY / "src/analyst_iv_diagnose/verify_reasons.py"
SEEDS = COPY / "tests/test_gate_seeds.py"
FILES = ["tests/test_rules.py", "tests/test_reasons_step5.py", "tests/test_verify_reasons.py", "tests/test_verify.py",
         "tests/test_each_form.py", "tests/test_end_to_end.py", "tests/test_gate_seeds.py"]
RET = "    return [*lines, *_holds(sentence, gate, cited), *_order(gate, report)]\n"
MUTANTS = {
  "drop the check (condition 7 never reported)":
      (RET, "    return [*lines, *_holds(sentence, gate, cited)]\n"),
  "drop the rival's source test (any investigate sentence of the kind discharges)":
      ("            and other.check in reads\n", ""),
  "drop the segment test (another segment's investigation discharges)":
      ("            and other.segment == gate.scope\n", ""),
  "drop the cause-kind test (an investigation of another kind discharges)":
      ("            and other.cause_kind == rival.cause_kind\n", ""),
  "an unreadable rival is skipped as if it did not fit (does_not_fit test widened to cannot_say)":
      ("        if rival.fit.state == \"does_not_fit\":\n            continue\n",
       "        if rival.fit.state in (\"does_not_fit\", \"cannot_say\"):\n            continue\n"),
  "seed-dependent: order waived when the event's scope_share is under 100":
      (RET, "    from analyst_iv_diagnose.hypotheses import relation_of\n"
            "    share = relation_of(ledger, gate.ev).get('scope_share')\n"
            "    waived = share is not None and float(share.text) < 100\n"
            "    return [*lines, *_holds(sentence, gate, cited), *([] if waived else _order(gate, report))]\n"),
}
def run(files):
    env = dict(os.environ, PYTHONPATH=str(COPY / "src"), PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
    cmd = [PY, "-m", "pytest", "-q", "--tb=no", "-rf", "-p", "no:randomly", *files]
    done = subprocess.run(cmd, cwd=COPY, env=env, capture_output=True, text=True, timeout=3000)
    return re.findall(r"^FAILED (\S+)", done.stdout, re.M), done.stdout.strip().splitlines()[-1]
seeds_text = SEEDS.read_text()
for name in sys.argv[1:] or ["(none)"] + list(MUTANTS):
    orig = F.read_text()
    try:
        if name in MUTANTS:
            old, new = MUTANTS[name]
            assert orig.count(old) == 1, (name, orig.count(old))
            F.write_text(orig.replace(old, new))
        SEEDS.write_text(seeds_text)
        with_f, with_last = run(FILES)
        SEEDS.unlink()
        without_f, without_last = run([x for x in FILES if "seeds" not in x])
    finally:
        F.write_text(orig); SEEDS.write_text(seeds_text)
    short = lambda xs: [x.replace("tests/", "")[:110] for x in xs]
    print(f"== {name}\n  with seeds test   : {with_last}\n    {short(with_f)[:12]}\n  without seeds test: {without_last}\n    {short(without_f)[:12]}", flush=True)
