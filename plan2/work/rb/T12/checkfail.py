import re, sys
sec = open(sys.argv[1]).read().split("\n")
out = open(sys.argv[2]).read().split("\n")
# the text blocks between '# expect: fail' bash block and '### Step 3'
start = next(i for i,l in enumerate(sec) if l.strip() == "# expect: fail" and "ratio_pipeline" in sec[i+1])
end = next(i for i in range(start, len(sec)) if sec[i].startswith("### Step 3"))
blocks = []; i = start
while i < end:
    if sec[i] == "```text":
        j = i+1; body=[]
        while sec[j] != "```": body.append(sec[j]); j+=1
        blocks.append((i+2, body)); i = j
    i += 1
summary_norm = lambda s: re.sub(r"in \d+\.\d+s", "in 0.XXs", s)
bad = 0
for first, body in blocks:
    it = iter([summary_norm(x) for x in out])
    for k, ln in enumerate(body):
        if not ln.strip(): continue
        if not any(ln == x for x in it):
            print("MISSING (block at line %d, +%d): %r" % (first, k, ln[:150])); bad += 1
            it = iter([summary_norm(x) for x in out])   # restart so later lines are judged alone
print("blocks", len(blocks), "missing", bad)
