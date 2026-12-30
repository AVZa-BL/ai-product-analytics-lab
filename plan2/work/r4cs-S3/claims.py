import importlib.util, sys, re
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
spec = importlib.util.spec_from_file_location("ch", P / "tools/check_headers.py")
ch = importlib.util.module_from_spec(spec); spec.loader.exec_module(ch)
SB = P / "sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose"
H = P / "base/analyst-iv/src/analyst_iv"
def load(mine, theirs):
    hs, ms = (H / theirs).read_text(), (SB / mine).read_text()
    head = ch.header(ms)
    return ch.definitions(hs), ch.definitions(ms), head
def left_out(mine, theirs):
    heavy, m, head = load(mine, theirs)
    adapted = ch.names(head, "Adapted here")
    originals = {w for _, w in adapted}
    return [n for n in heavy if n not in m and n not in originals], heavy, m
if __name__ == "__main__":
    mine, theirs = sys.argv[1], sys.argv[2]
    gone, heavy, m = left_out(mine, theirs)
    head = ch.header((SB / mine).read_text())
    named = [n for n, _ in ch.names(head, "Left out here")]
    print(mine, "heavy defs", len(heavy), "left out", len(gone))
    print("left out, not named in the header:", [n for n in gone if n not in named])
    print("named in the header but not left out:", [n for n in named if n not in gone and not re.fullmatch(r"\d+ other definitions", n)])
