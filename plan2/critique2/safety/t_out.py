from harness import *
import os, io, contextlib
def go(d, *extra, out):
    args = ["diagnose","--header",str(d/"header.md"),"--brief",str(d/"brief.md"),"--breakdown",str(d/"breakdown.csv"),"--no-model","--out",str(out),*extra]
    err = io.StringIO()
    with contextlib.redirect_stderr(err): st = main(args)
    return st, err.getvalue().strip().splitlines()[-1][-160:]
d = case_copy("out1")
victim = ROOT/"work/victim.txt"; victim.write_text("PRECIOUS\n")
out = d/"o"; out.mkdir()
os.symlink(victim, out/"diagnosis.md")
print("symlink diagnosis.md, no force:", go(d, out=out))
print("   victim:", victim.read_text().strip())
print("symlink diagnosis.md, force:", go(d, "--force", out=out))
print("   victim:", victim.read_text().strip(), "| diagnosis.md is symlink:", (out/"diagnosis.md").is_symlink())
# planted .part symlink
out2 = d/"o2"; out2.mkdir()
os.symlink(victim, out2/".diagnosis.md.part")
print("planted part symlink:", go(d, out=out2), "victim:", victim.read_text().strip())
# dangling symlink diagnosis.json without force
out3 = d/"o3"; out3.mkdir()
os.symlink(ROOT/"work/nonexistent_target", out3/"diagnosis.json")
print("dangling symlink json, no force:", go(d, out=out3), "| target created:", (ROOT/"work/nonexistent_target").exists())
# --out with traversal
print("out ..:", go(d, out=d/"a"/".."/"o4"))
# read-only out folder
out5 = d/"o5"; out5.mkdir(); os.chmod(out5, 0o555)
print("ro out (root ignores perms):", go(d, out=out5))
