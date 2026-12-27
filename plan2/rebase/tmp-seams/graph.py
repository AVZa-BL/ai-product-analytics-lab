import ast, sys, pathlib
root = pathlib.Path(sys.argv[1])/"src"/"analyst_iv"
mods = {}
for f in sorted(root.rglob("*.py")):
    rel = f.relative_to(root).with_suffix("")
    name = ".".join(rel.parts)
    if name.endswith("__init__"): name = name[:-9] or "analyst_iv"
    mods[name] = f
def deps(f):
    out = set()
    t = ast.parse(f.read_text())
    for n in ast.walk(t):
        if isinstance(n, ast.ImportFrom):
            if n.module and n.module.startswith("analyst_iv"):
                m = n.module[len("analyst_iv"):].lstrip(".")
                if m: out.add(m)
                else:
                    for a in n.names: out.add(a.name)
            elif n.module is None and n.level==0:
                pass
            elif n.level>0:
                out.add("REL:"+str(n.module))
            elif n.module and n.module.split(".")[0] not in sys.stdlib_module_names:
                out.add("EXT:"+n.module.split(".")[0])
        elif isinstance(n, ast.Import):
            for a in n.names:
                if a.name.startswith("analyst_iv"):
                    out.add(a.name[len("analyst_iv"):].lstrip("."))
                elif a.name.split(".")[0] not in sys.stdlib_module_names:
                    out.add("EXT:"+a.name.split(".")[0])
    return out
G = {n: deps(f) for n, f in mods.items()}
if len(sys.argv) > 2:
    start = sys.argv[2:]
    seen = set(); stack = list(start)
    while stack:
        m = stack.pop()
        if m in seen or m.startswith("EXT:") or m.startswith("REL:"): continue
        seen.add(m); stack += [d for d in G.get(m, ())]
    print("closure:", sorted(seen))
    ext = sorted({d for m in seen for d in G.get(m, ()) if d.startswith("EXT:")})
    print("external:", ext)
else:
    for n in sorted(G): print(n, sorted(G[n]))
