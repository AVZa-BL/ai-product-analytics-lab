import json, sys, re, subprocess
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/T25")
import mutate
V = "src/analyst_iv_diagnose/verify.py"
lines = {
 "check_evidence": "        *check_evidence(report, ledger),\n",
 "check_figures": "        *check_figures(report, ledger, closed),\n",
 "check_binding": "        *check_binding(report, ledger, closed),\n",
 "check_claims": "        *check_claims(report, ledger, closed, gates),\n",
 "check_gates": "        *check_gates(report, ledger, gates),\n",
 "check_reasons": "        *check_reasons(report, ledger, closed, gates),\n",
}
for name, line in lines.items():
    path = mutate.MUT / V
    text = path.read_text()
    assert text.count(line) == 1, name
    path.write_text(text.replace(line, ""))
    try:
        env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": str(mutate.MUT / "src"), "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_ADDOPTS": "-p no:cacheprovider"}
        out = subprocess.run([str(mutate.PY), "-m", "pytest", "tests/test_tamper.py", "-q", "--tb=no"], cwd=mutate.MUT, env=env, capture_output=True, text=True).stdout
    finally:
        path.write_text(text)
    print(name, re.findall(r"^FAILED \S+\[(.*?)\]", out, re.M), flush=True)
