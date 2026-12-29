src = open("t5/exports.py").read().split("ident = lambda t: t")[0]
src = src.replace('print(f"[{label}] ran; {len(md.splitlines())} lines; matching:")', 'open(f"t5/out_{label.split()[0]}.md","w").write(md); print(f"[{label}] ran; {len(md.splitlines())} lines; matching:")')
exec(src)
run("base baseline", {}, grep=("zzzz",))
run("ios lower", {"retention": lambda t: t.replace(",iOS",",ios").replace(",Android",",android")}, grep=("zzzz",))
