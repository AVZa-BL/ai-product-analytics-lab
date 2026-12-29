import io, sys, os, contextlib
from h import *
from analyst_iv_diagnose.cli import main
import tempfile

def cli(args):
    err = io.StringIO(); out = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
        code = main(args)
    return code, out.getvalue(), err.getvalue()

d = setup()
o = Path(tempfile.mkdtemp(dir=str(d)))
def run(label, flags, **kw):
    out = d / ("out_" + label)
    code, so, se = cli(["diagnose", *flags, "--no-model", "--out", str(out)])
    print(f"== {label}: exit {code}, stdout {len(so)} bytes, stderr {len(se)} chars")
    for l in se.splitlines()[:6]: print("   ", repr(l[:300]))
    return code, so, se

base = ["--header", str(d/"header.md"), "--breakdown", str(d/"breakdown.csv"), "--changelog", str(d/"changelog.csv")]
run("ok", base + ["--retention", str(d/"retention.csv")])
run("missing", base + ["--retention", str(d/"nope.csv")])
run("dir", base + ["--retention", str(d)])
(d/"big.csv").write_bytes(b"a,b\n" + b"x"*20_000_001)
run("big", base + ["--retention", str(d/"big.csv")])
# hostile file name
for nm in ["a\nstatus: ok; wrote x.csv", "a\u2028status: ok", "x\x1b[2Jy", "a'b", "a\"b", "a<b>.csv"]:
    p = d / (nm + ".csv") if "\x1b" not in nm else d / ("x\x1b[2Jy.csv")
    try:
        p.write_bytes((d/"retention.csv").read_bytes())
    except Exception as e:
        print("cannot write name", repr(nm), e); continue
    run("name-" + str(abs(hash(nm)))[:4], base + ["--retention", str(p)])
# --breakdown with retention header
h = (d/"header.md").read_text().replace("basis:", "headline: retention\nbasis:")
(d/"hret.md").write_text(h)
run("ret-headline-with-breakdown", ["--header", str(d/"hret.md"), "--breakdown", str(d/"breakdown.csv"), "--retention", str(d/"retention.csv")])
run("ret-headline-no-retention", ["--header", str(d/"hret.md")])
