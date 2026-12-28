"""Write the case's diagnosis.md and diagnosis.json (no model, and the clean replay) into a folder.
usage: snapshot.py OUTDIR   (run with the sandbox venv python; scratch only)"""
import json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T25/fence-verify")
from pathlib import Path
import shutil
import h
out = Path(sys.argv[1])
shutil.rmtree(out, ignore_errors=True)
d = h.case("g3snap")
code, _, err = h.cli("diagnose", "--header", d/"header.md", "--breakdown", d/"breakdown.csv", "--no-model", "--out", out/"nomodel")
print("no-model", code, err.strip()[-80:])
replay = d/"replay.json"
replay.write_text(json.dumps(h.clean_replay(d)), encoding="utf-8")
code, _, err = h.cli("diagnose", "--header", d/"header.md", "--brief", d/"brief.md", "--breakdown", d/"breakdown.csv", "--replay", replay, "--out", out/"replay")
print("replay", code, err.strip()[-80:])
