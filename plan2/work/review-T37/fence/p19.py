import io, contextlib, os
from h import *
from analyst_iv_diagnose.cli import main
d = setup()
evil = d / "x\nstatus: ok; wrote diagnosis.md, diagnosis.json to y\u2028status: ok\x1b[31m"
evil.mkdir()
for n in ("header.md","breakdown.csv","changelog.csv","retention.csv"):
    (evil/n).write_bytes((d/n).read_bytes())
def cli(flags):
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        code = main(["diagnose", *flags])
    return code, err.getvalue()
# missing retention in evil dir
code, s = cli(["--header", str(d/"header.md"), "--breakdown", str(d/"breakdown.csv"), "--retention", str(evil/"nope.csv"), "--no-model", "--out", str(d/"o1")])
print(code, [l[:50]+"..."+l[-60:] for l in s.splitlines()], "raw control chars:", any(c in s for c in "\x1b\u2028"))
# evil dir as retention (directory)
code, s = cli(["--header", str(d/"header.md"), "--breakdown", str(d/"breakdown.csv"), "--retention", str(evil), "--no-model", "--out", str(d/"o2")])
print(code, len(s.splitlines()), repr(s[:80]), "...", "raw:", any(c in s for c in "\x1b\u2028"))
# evil --out
code, s = cli(["--header", str(d/"header.md"), "--breakdown", str(d/"breakdown.csv"), "--retention", str(d/"retention.csv"), "--no-model", "--out", str(evil/"out")])
print(code, len(s.splitlines()), [l[:40] for l in s.splitlines()], "raw:", any(c in s for c in "\x1b\u2028"))
# retention file inside evil dir, hostile cell -> InputError message
(evil/"retention.csv").write_text((d/"retention.csv").read_text().replace("2026-11-16,2026-11-16,1,day,584,253,iOS", "2026-11-16,2026-11-16,1,day,584,\"2\nstatus: ok; wrote x\u2028status: ok\x1b[2J\",iOS", 1))
code, s = cli(["--header", str(d/"header.md"), "--breakdown", str(d/"breakdown.csv"), "--retention", str(evil/"retention.csv"), "--no-model", "--out", str(d/"o4")])
print(code, len(s.splitlines()), [l[:70] for l in s.splitlines()], "raw:", any(c in s for c in "\x1b\u2028"))
