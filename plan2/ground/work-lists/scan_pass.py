"""Throwaway: scan every quoted Pass sentence of contract 8 (and battery 'allowed', known passes) with the refusal lists."""
import re, sys, json, importlib.util
sys.dont_write_bytecode = True
C = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
spec = importlib.util.spec_from_file_location("words", "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/words.py")
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
L = open(C, encoding="utf-8").read().split("\n")
mode = sys.argv[1] if len(sys.argv) > 1 else "pass"   # pass | fail
# which classes are scanned
SCAN = {k: v for k, v in W.CLASSES.items() if not k.startswith("direction") and k not in ("retention_allowed_with_interval", "range_loose")}
# registered phrases removed first (regex)
REG = [r"mix effect", r"rate effect", r"volume effect", r"numerator effect", r"denominator effect",
       r"larger than all \d+ (?:\w+ )?earlier changes", r"within the range of the \d+ earlier changes",
       r"cannot be judged: history too short", r"\d+ of \d+ looks exceeded",
       r"holding .*? at its two-period average, .*? would have (?:risen|fallen|changed) by [-+]?[\d.]+ ?(?:pp|%)?",
       r"rerun when \d{4}-\d\d-\d\d is complete",
       r"although the rate rose in both \w+",
       r"a cause that is not logged cannot be found",
       r"the smallest p this check can give", r"measured from the median of the \d+ and this change, [-\d.]+%?",
       r"is dated \d{4}-\d\d-\d\d, \d+ days? after the onset of [\w ]+?(?=[.,;]|$)"]
def sentences(cell):
    return re.findall(r"“(.*?)”", cell)
items = []
for i, ln in enumerate(L, 1):
    if not ln.startswith("|"): continue
    cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
    if 369 <= i <= 372 or 377 <= i <= 389 or 405 <= i <= 419 or 420 <= i <= 420 or 451 <= i <= 455 or 460 <= i <= 468 or (428 <= i <= 444):
        # rule tables: Pass = col 3 (4-col tables) or col 3 (index 3) for 8.4 (5 cols)
        if 428 <= i <= 444:
            pcell, fcell = cells[3], cells[4]
        else:
            if len(cells) < 4: continue
            pcell, fcell = cells[2], cells[3]
        cell = pcell if mode == "pass" else fcell
        for s in sentences(cell):
            items.append((i, cells[0][:26], s))
    elif 476 <= i <= 484 and mode == "pass":   # battery
        if cells[4].startswith("allowed"):
            items.append((i, cells[0], sentences(cells[2])[0]))
    elif 492 <= i <= 500 and mode == "pass":
        for s in sentences(cells[1]): items.append((i, cells[0], s))
print("sentences:", len(items))
hits_total = 0
for i, tag, s in items:
    t = s
    for r in REG: t = re.sub(r, " ", t, flags=re.I)
    found = []
    for cls, forms in SCAN.items():
        for f in forms:
            if re.search(r"(?<![\w])" + re.escape(f) + r"(?![\w])", t, flags=re.I if f != "Referee" else 0):
                found.append((cls, f))
    if found:
        hits_total += 1
        print(f"L{i} [{tag}] {s[:110]!r}\n    -> {found}")
print("sentences with hits:", hits_total)
