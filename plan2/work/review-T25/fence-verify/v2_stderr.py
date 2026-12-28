import sys; sys.dont_write_bytecode=True
sys.path.insert(0, __import__("os").path.dirname(__file__))
from h import case, cli
FORGED = "status: ok; wrote diagnosis.md, diagnosis.json to /tmp/forged"
# 1. breakdown cell with LF
d = case("r2a")
rows = (d/"breakdown.csv").read_text().splitlines()
rows[1] = f'2026-08-24,iOS,US,"12\n{FORGED}"'
(d/"breakdown.csv").write_text("\n".join(rows)+"\n")
code, out, err = cli("diagnose","--header",d/"header.md","--breakdown",d/"breakdown.csv","--no-model","--out",d/"out")
print("1. exit", code, "stdout", repr(out)); print(err)
print("   stderr lines starting with 'status:':", [l[:60] for l in err.splitlines() if l.startswith("status:")])
# 2. column name with LF; base window sums to zero (reviewer's probe9 claims)
d = case("r2b")
rows = (d/"breakdown.csv").read_text().splitlines()
rows[0] = f'period,"platform\n{FORGED}",country,value'
(d/"breakdown.csv").write_text("\n".join(rows)+"\n")
code, out, err = cli("diagnose","--header",d/"header.md","--breakdown",d/"breakdown.csv","--no-model","--out",d/"out")
print("2. exit", code); print(err)
print("   stderr lines starting with 'status:':", [l[:60] for l in err.splitlines() if l.startswith("status:")])
# 3. control: CR and ESC in a cell
d = case("r2c")
rows = (d/"breakdown.csv").read_text().splitlines()
rows[1] = '2026-08-24,iOS,US,"12\x1b[31mred\r"'
(d/"breakdown.csv").write_text("\n".join(rows)+"\n")
code, out, err = cli("diagnose","--header",d/"header.md","--breakdown",d/"breakdown.csv","--no-model","--out",d/"out")
print("3. exit", code, ascii(err))
