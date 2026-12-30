"""build_tree.py UPTO OUTDIR: the tree of the plan as the CURRENT sections write it after task UPTO (a number).
Start: the replay repository's commit of task UPTO-1... no: of the last task whose commit is given; overlay every FILE block
of the sections T00..T<UPTO> in order (last quote wins). Prints the files of the old tree that no section quotes."""
import re, subprocess, sys, io, tarfile
from pathlib import Path
P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
BLOCK = re.compile(r"<!-- (?P<kind>file|patch|copy): (?P<path>[^ ]+?)(?: from (?P<src>[^ ]+?))? -->\n(?P<fence>`{3,})[^\n]*\n(?:(?P=fence)\n|(?P<body>.*?)\n(?P=fence)\n)", re.S)
upto = int(sys.argv[1]); commit = sys.argv[2]; out = Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
tar = subprocess.run(["git", "-C", str(P2/"work/partial-i/root"), "archive", commit], check=True, capture_output=True).stdout
tarfile.open(fileobj=io.BytesIO(tar)).extractall(out)
quoted = set()
for n in range(0, 38):
    p = P2/"sections"/f"T{n:02d}.md"
    for m in BLOCK.finditer(p.read_text(encoding="utf-8")):
        if m.group("kind") != "file":
            continue
        quoted.add(m.group("path"))
        if n <= upto:
            body = m.group("body")
            f = out/m.group("path")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("" if body is None else body + "\n", encoding="utf-8")
unq = sorted(str(f.relative_to(out)) for f in (out/"analyst-iv-diagnose").rglob("*") if f.is_file() and str(f.relative_to(out)) not in quoted and "__pycache__" not in str(f))
print("\n".join(unq))
