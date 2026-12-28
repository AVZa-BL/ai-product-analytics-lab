import re, subprocess
from pathlib import Path
B = Path(__file__).parent
SRC = B/"m1/analyst-iv-diagnose/src/analyst_iv_diagnose"
TESTS = ["tests/test_verify.py","tests/test_end_to_end.py","tests/test_repair.py","tests/test_draft.py","tests/test_diagnose.py","tests/test_tamper.py"]
ROW = "no-repair-is-allowed"
OLD = "    return report.without({item.sentence.id for item in dropped}), dropped"
MUT = [
 ("drop_failed also drops the last sentence when any is dropped", "verify.py", OLD,
  "    return report.without({item.sentence.id for item in dropped} | ({report.sentences[-1].id} if dropped else set())), dropped"),
 ("drop_failed also drops the first sentence when any is dropped", "verify.py", OLD,
  "    return report.without({item.sentence.id for item in dropped} | ({report.sentences[0].id} if dropped else set())), dropped"),
 ("drop_failed also drops the sentence after each failed one", "verify.py", OLD,
  "    ids = {item.sentence.id for item in dropped}\n    ids |= {report.sentences[i+1].id for i, s in enumerate(report.sentences[:-1]) if s.id in ids}\n    return report.without(ids), dropped"),
 ("drop_failed drops nothing when only one sentence fails", "verify.py", OLD,
  "    return report.without({item.sentence.id for item in dropped} if len(dropped) != 1 else set()), dropped"),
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
