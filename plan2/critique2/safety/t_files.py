from harness import *
from mdcheck import anomalies
import os, stat, io, contextlib
# 1) hostile file name
d = case_copy("fn1")
name = "evil](http:__x) *b* `c` & $x$ @u.md"
(d/"brief.md").rename(d/name)
args = ["diagnose","--header",str(d/"header.md"),"--brief",str(d/name),"--breakdown",str(d/"breakdown.csv"),"--no-model","--out",str(d/"out")]
err = io.StringIO()
with contextlib.redirect_stderr(err): st = main(args)
print("hostile name status", st, err.getvalue().strip()[-120:])
md = (d/"out/diagnosis.md").read_text() if (d/"out/diagnosis.md").exists() else ""
print([l for l in md.splitlines() if "evil" in l][:2], [a for a in anomalies(md) if a[0]!="heading"])
# 2) symlink input
d = case_copy("sym")
os.rename(d/"brief.md", d/"real_brief.md"); os.symlink("/etc/passwd", d/"brief.md")
err = io.StringIO()
with contextlib.redirect_stderr(err): st = main(["diagnose","--header",str(d/"header.md"),"--brief",str(d/"brief.md"),"--breakdown",str(d/"breakdown.csv"),"--no-model","--out",str(d/"out")])
print("symlink input:", st, err.getvalue().strip()[-150:])
# symlinked parent dir (allowed?)
d = case_copy("sym2")
link = ROOT/"work"/"sym2_link"
if link.is_symlink(): link.unlink()
os.symlink(d, link)
err = io.StringIO()
with contextlib.redirect_stderr(err): st = main(["diagnose","--header",str(link/"header.md"),"--breakdown",str(link/"breakdown.csv"),"--no-model","--out",str(d/"out")])
print("symlinked folder:", st, err.getvalue().strip()[-100:])
# 3) FIFO input
d = case_copy("fifo")
os.mkfifo(d/"brief.md") if not (d/"brief.md").exists() else None
