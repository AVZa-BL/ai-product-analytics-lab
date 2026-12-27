import ast, sys
from pathlib import Path
H=Path(sys.argv[1])/"src"/"analyst_iv"
def modname(p):
    r=p.relative_to(H).with_suffix("")
    parts=list(r.parts)
    if parts[-1]=="__init__": parts=parts[:-1]
    return ".".join(["analyst_iv"]+parts)
mods={modname(p):p for p in H.rglob("*.py")}
def deps(m):
    out=set()
    t=ast.parse(mods[m].read_text())
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom) and n.level==0 and n.module:
            if n.module=="analyst_iv":
                for a in n.names:
                    cand=f"analyst_iv.{a.name}"
                    if cand in mods: out.add(cand)
                out.add("analyst_iv")
            elif n.module.startswith("analyst_iv."):
                out.add(n.module)
                for a in n.names:
                    cand=f"{n.module}.{a.name}"
                    if cand in mods: out.add(cand)
        elif isinstance(n,ast.Import):
            for a in n.names:
                if a.name.startswith("analyst_iv"): out.add(a.name)
    return {d for d in out if d in mods}
def closure(m):
    seen=set(); stack=[m]
    while stack:
        x=stack.pop()
        if x in seen: continue
        seen.add(x)
        stack.extend(deps(x)-seen)
    return seen-{m}
if __name__=="__main__":
    for m in sys.argv[2:]:
        name="analyst_iv."+m
        print(f"{name}: direct={sorted(d.removeprefix('analyst_iv.') for d in deps(name))}")
        print(f"   closure={sorted(d.removeprefix('analyst_iv.') for d in closure(name))}")
