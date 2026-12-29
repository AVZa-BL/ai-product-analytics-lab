from harness import *
import io, contextlib
d = case_copy("flags")
def go(*extra, out=None):
    args = ["diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),"--no-model","--out",str(out or d/"o"),"--force",*extra]
    err = io.StringIO()
    with contextlib.redirect_stderr(err): st = main(args)
    return st, repr(err.getvalue()[-260:])
print(go("--current","\x1b[31m2026\nstatus: ok; wrote x\u2028y"))
print(go("--current","2026-11-23.."+"9"*5000))
print(go(out="/proc/nope/x"))
print(go(out=d/("a"*300)))
print(go(out=d/"header.md"))
# replay path hostile
print(go("--replay", "/etc/passwd"))
