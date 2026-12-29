import sys, re
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from probe_lib import *
for s in "ABC":
    code, err, out, md, js, _ = run(files(s))
    print("set", s, "exit", code, "stderr:", err.strip()[-120:], "stdout:", repr(out))
    for l in md.splitlines():
        m = re.match(r"(ev\d) .*gate\.state (.*)", l)
        if m: print("  ", m.group(1), m.group(2))
    blockers = [l.split(":")[0] for l in section(md, "## Not shown")]
    print("  blockers:", [b for b in blockers if b.startswith("- ")])
    print("  headings:", headings(md))
