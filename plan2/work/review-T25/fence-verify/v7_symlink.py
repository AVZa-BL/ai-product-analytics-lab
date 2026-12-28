import sys, os; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from pathlib import Path
from h import case, cli
d = case("r7")
out = d/"out"; out.mkdir()
victim = d/"victim.txt"; victim.write_text("PRECIOUS\n")
os.symlink(victim, out/".diagnosis.md.part")
code,_,err = cli("diagnose","--header",d/"header.md","--breakdown",d/"breakdown.csv","--no-model","--out",out)
print("exit", code, "(no --force)"); print(err.strip().splitlines()[-1][:120])
print("victim now starts with:", repr(victim.read_text()[:60]))
print("final diagnosis.md is a symlink:", (out/"diagnosis.md").is_symlink())
# second variant: planted symlink at the final name diagnosis.md with --force
d2 = case("r7b"); out2 = d2/"out"; out2.mkdir()
victim2 = d2/"victim2.txt"; victim2.write_text("PRECIOUS2\n")
os.symlink(victim2, out2/"diagnosis.md")
code,_,err = cli("diagnose","--header",d2/"header.md","--breakdown",d2/"breakdown.csv","--no-model","--out",out2,"--force")
print("final-name symlink with --force: exit", code, "| victim2:", repr(victim2.read_text()[:30]), "| diagnosis.md is symlink:", (out2/"diagnosis.md").is_symlink())
