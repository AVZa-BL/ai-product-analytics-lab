import json, re, subprocess, sys
from pathlib import Path

SB = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
PY = SB / ".venv/bin/python"
HYP = "src/analyst_iv_diagnose/hypotheses.py"
CT = "src/analyst_iv_diagnose/computed_table.py"
GS = "tests/test_gate_states_retention.py"
RP = "tests/test_retention_pipeline.py"

MUTS = [
    ("T35", HYP, "_pp rounds half to even again (the old format)",
     '''    points = (Decimal(text) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)''',
     '''    points = (Decimal(text) * 100).quantize(Decimal("0.01"))''', [GS]),
    ("T35", HYP, "_pp truncates in place of rounding half up",
     "rounding=ROUND_HALF_UP)\n    return f\"{points:+.2f}\"", "rounding=ROUND_DOWN)\n    return f\"{points:+.2f}\"", [GS]),
    ("T35", HYP, "_pp gives a zero its sign (+0.00 or -0.00)",
     '''    return f"{points:+.2f}" if points else "0.00"''',
     '''    return f"{points:+.2f}"''', [GS]),
    ("T35", HYP, "_pp writes a positive figure without its plus sign",
     '''    return f"{points:+.2f}" if points else "0.00"''',
     '''    return f"{points:.2f}" if points else "0.00"''', [GS]),
    ("T35", HYP, "the total is read from the split of its age (it has none) in place of the movement of its age",
     '''        change = _find(ledger, "movement", **cell, stat="change_pp")''',
     '''        change = _split_of(ledger, scope, age).get("rate_change_pp")''', [GS]),
    ("T35", HYP, "the total's detail names the wrong age or interval: reads the interval of the base window",
     '''    cell = {"win": "W1", "seg": scope, "age": age}
    if scope == "all":''',
     '''    cell = {"win": "W1", "seg": scope, "age": age}
    if scope == "all":
        cell = {"win": "W0", "seg": scope, "age": age}''', [GS]),
    ("T34", CT, "the looks count an interval on its exact float again (a low of 0.0000000248 exceeds)",
     '''tuple(_excludes_zero(i.low, i.high) for i in intervals)''',
     '''tuple(i.low > 0 or i.high < 0 for i in intervals)''', [RP]),
    ("T34", CT, "the looks count a contrast on its exact float again",
     '''tuple(_excludes_zero(c.low, c.high) for c in computed.contrasts)''',
     '''tuple(c.low > 0 or c.high < 0 for c in computed.contrasts)''', [RP]),
    ("T34", CT, "the looks read the interval at five decimals, not the six that are printed",
     '''    return _written("pp", low) > 0 or _written("pp", high) < 0''',
     '''    return round(low, 5) > 0 or round(high, 5) < 0''', [RP]),
    ("T34", CT, "the looks read only the low end of an interval",
     '''    return _written("pp", low) > 0 or _written("pp", high) < 0''',
     '''    return _written("pp", low) > 0''', [RP]),
    ("T34", CT, "the looks read only the high end of an interval",
     '''    return _written("pp", low) > 0 or _written("pp", high) < 0''',
     '''    return _written("pp", high) < 0''', [RP]),
    ("T34", CT, "the looks truncate the interval at six decimals in place of rounding half up",
     '''    return _written("pp", low) > 0 or _written("pp", high) < 0''',
     '''    return int(low * 1_000_000) > 0 or int(high * 1_000_000) < 0''', [RP]),
    ("T34", CT, "an entry's number is no longer rounded half up (the shared rounding of number_fact)",
     '''    rounded = exact.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    return abs(rounded)''',
     '''    rounded = exact.quantize(Decimal(1).scaleb(-decimals))
    return abs(rounded)''', [RP]),
]

only = sys.argv[1:]  # indexes
out = []
for i, (task, rel, change, old, new, tests) in enumerate(MUTS):
    if only and str(i) not in only:
        continue
    path = SB / rel
    orig = path.read_bytes()
    text = orig.decode()
    assert text.count(old) == 1, (i, change, text.count(old))
    path.write_text(text.replace(old, new))
    try:
        r = subprocess.run([str(PY), "-m", "pytest", *tests, "-q", "--tb=no", "-rf", "-p", "no:cacheprovider", "-x" if False else "-q"],
                           cwd=SB, capture_output=True, text=True, timeout=600)
    finally:
        path.write_bytes(orig)
    assert path.read_bytes() == orig
    failed = re.findall(r"^FAILED (\S+)", r.stdout, re.M)
    out.append({"i": i, "task": task, "change": change, "caught": bool(failed), "failed": failed, "n_failed": len(failed), "tail": r.stdout.strip().splitlines()[-1]})
    print(json.dumps(out[-1]), flush=True)
Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixc-G4/mutation_results.json").write_text(json.dumps(out, indent=1))
