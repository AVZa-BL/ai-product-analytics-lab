import re, subprocess
from pathlib import Path
B = Path(__file__).parent
SRC = B/"m1/analyst-iv-diagnose/src/analyst_iv_diagnose"
TESTS = ["tests/test_verify.py","tests/test_end_to_end.py","tests/test_repair.py","tests/test_draft.py","tests/test_diagnose.py","tests/test_tamper.py"]
ROW = "no-repair-is-allowed"
MUT = [
 ("run_draft uses DEFAULT_MAX_REPAIRS", "verify.py", "        max_repairs=max_repairs,\n        on_attempt=on_attempt,", "        max_repairs=DEFAULT_MAX_REPAIRS,\n        on_attempt=on_attempt,"),
 ("run_draft max_repairs+1", "verify.py", "        max_repairs=max_repairs,\n        on_attempt=on_attempt,", "        max_repairs=max_repairs + 1,\n        on_attempt=on_attempt,"),
 ("repair loop number <= max_repairs+1", "repair.py", "number <= max_repairs:", "number <= max_repairs + 1:"),
 ("without() renumbers kept sentences", "draft.py", "            sentences=tuple(sentence for sentence in self.sentences if sentence.id not in ids)\n",
  "            sentences=tuple(__import__('dataclasses').replace(s, id=f'S{i}') for i, s in enumerate((s for s in self.sentences if s.id not in ids), 1))\n"),
 ("Dropped keeps no problems", "verify.py", "Dropped(sentence=sentence, problems=found)", "Dropped(sentence=sentence, problems=found[:0])"),
 ("conditions_on_kept_set not read", "verify.py", "(*verify(kept, ledger, gates, closed), *conditions_on_kept_set(kept, gates))", "(*verify(kept, ledger, gates, closed),)"),
 ("on_attempt not passed", "verify.py", "        max_repairs=max_repairs,\n        on_attempt=on_attempt,", "        max_repairs=max_repairs,\n        on_attempt=None,"),
 ("kept returned is the first parse (never dropped)", "verify.py", "    return DraftOutcome(kept=kept, dropped=dropped, log=result.log)", "    return DraftOutcome(kept=result.parsed, dropped=dropped, log=result.log)"),
]
for label, f, old, new in MUT:
    p = SRC/f; cur = p.read_text(); assert cur.count(old)==1, (label, cur.count(old))
    p.write_text(cur.replace(old,new))
    try:
        out = subprocess.run([str(B/"rv.sh"),"m1",*TESTS,"-q","--tb=no","-rf"],capture_output=True,text=True).stdout
    finally:
        p.write_text(cur)
    failed = re.findall(r"^FAILED (\S+)", out, re.M)
    row = [x for x in failed if ROW in x]
    print(f"{label}: {len(failed)} failed; row failed={bool(row)}; only-row={failed==row and bool(row)}")
    for x in failed: print("    ", x.replace("tests/",""))
