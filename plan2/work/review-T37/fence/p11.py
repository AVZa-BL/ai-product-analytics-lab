import io, contextlib, csv
from h import *
from analyst_iv_diagnose.cli import main
rows = list(csv.reader(open(BASE / "retention.csv", encoding="utf-8")))
big = "9" * 131000 + "x"
out = [rows[0]]
for i, r in enumerate(rows[1:]):
    r = list(r)
    if i < 40: r[5] = big
    out.append(r)
buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(out)
d = setup(retention=buf.getvalue())
err = io.StringIO()
with contextlib.redirect_stderr(err):
    code = main(["diagnose", "--header", str(d/"header.md"), "--breakdown", str(d/"breakdown.csv"), "--retention", str(d/"retention.csv"), "--no-model", "--out", str(d/"o")])
s = err.getvalue()
print("exit", code, "stderr chars", len(s), "lines", len(s.splitlines()), "first line", len(s.splitlines()[0]))
