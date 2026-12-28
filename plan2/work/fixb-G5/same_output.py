"""Run the case through the command and print a digest of what it wrote; used with two PYTHONPATHs."""
import contextlib, hashlib, io, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
import analyst_iv_diagnose
from tests.case_data import DAY_PAIR_FLAGS, file_set
from analyst_iv_diagnose.cli import main
print("package from", Path(analyst_iv_diagnose.__file__).parent)
out_root = Path(sys.argv[1])
for name, extra in (("day_pair", ["--current", DAY_PAIR_FLAGS["current"], "--base", DAY_PAIR_FLAGS["base"]]), ("A", []), ("A_with_players_of_B", []), ("B", []), ("C", [])):
    files = {**file_set("A"), "players": file_set("B")["players"]} if name == "A_with_players_of_B" else file_set(name)
    out = out_root / name
    argv = ["diagnose", *(f"--{role}={path}" for role, path in files.items()), "--no-model", f"--out={out}", *extra]
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        code = main(argv)
    digest = {n: hashlib.md5((out / n).read_bytes()).hexdigest() for n in ("diagnosis.md", "diagnosis.json") if (out / n).exists()}
    print(name, code, digest)
