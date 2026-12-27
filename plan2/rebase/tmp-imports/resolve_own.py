import ast, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from defs import top
root=Path(sys.argv[1]); pkg=root/"src"/"analyst_iv_diagnose"
mods={}
for p in pkg.rglob("*.py"):
    r=p.relative_to(pkg).with_suffix("").parts
    r=r[:-1] if r[-1]=="__init__" else r
    mods[".".join(("analyst_iv_diagnose",)+r)]=p
problems=[]; n=0; third=set(); edges={}
for folder in ("src","tests"):
  for p in sorted((root/folder).rglob("*.py")):
    t=ast.parse(p.read_text())
    cur=str(p.relative_to(root))
    for node in ast.walk(t):
        if isinstance(node,ast.ImportFrom):
            if node.level:
                problems.append(f"{cur}:{node.lineno}: relative import level {node.level} {node.module}")
                continue
            m=node.module or ""
            top1=m.split(".")[0]
            if top1 in ("referee","numpy","scipy","yaml","analytics_lab","docx","lxml"): third.add((cur,node.lineno,m))
            if m=="analyst_iv_diagnose" or m.startswith("analyst_iv_diagnose."):
                n+=1
                if m not in mods: problems.append(f"{cur}:{node.lineno}: module {m} missing"); continue
                d=top(mods[m])
                for a in node.names:
                    if a.name in d: continue
                    sub=f"{m}.{a.name}"
                    if sub in mods: continue
                    problems.append(f"{cur}:{node.lineno}: {m}.{a.name} not defined")
                if folder=="src": edges.setdefault(cur,set()).add(m)
        elif isinstance(node,ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in ("referee","numpy","scipy","yaml","analytics_lab","docx","lxml"): third.add((cur,node.lineno,a.name))
print("own imports checked:", n)
print("problems:", problems)
print("forbidden third-party imports:", sorted(third))
for k in sorted(edges):
    if any(x in k for x in ("errors","vocab","ledger","problems","fence","repair","readers/text","readers/docx")):
        print(k, "->", sorted(e.removeprefix("analyst_iv_diagnose.") for e in edges[k]))
