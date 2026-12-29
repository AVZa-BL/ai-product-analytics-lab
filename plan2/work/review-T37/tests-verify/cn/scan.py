import re, pathlib
P=pathlib.Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
rep=open("report.txt").read()
# exclude dates
rep2=re.sub(r"\d{4}-\d\d-\d\d","",rep)
figs=sorted(set(re.findall(r"\d+\.\d\d(?!\d)",rep2)))
print(len(figs),"two-decimal figures (unique)")
files=[p for p in (P/"tests").rglob("*") if p.is_file() and p.suffix in (".py",".json",".md",".csv",".txt") and "__pycache__" not in p.parts]
texts={p:p.read_text(errors="ignore") for p in files}
absent=[]
for f in figs:
    hits=[p for p,t in texts.items() if f in t and p.suffix in(".py",".json")]
    if not hits: absent.append(f)
print("absent in tests/**/*.py and *.json:",absent)
# show in which report lines
for f in absent:
    for l in rep.splitlines():
        if re.search(r"(?<![\d.])"+re.escape(f)+r"(?!\d)",l): print(f, "|", l[:140])
