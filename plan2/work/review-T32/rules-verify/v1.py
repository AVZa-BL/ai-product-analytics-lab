from vlib import *
R = rows("reasons")
FREE = next(r for r in R if r["id"]=="D16-free" and r["ok"])
T = FREE["text"]
print(repr(T))
print("cites", FREE["cites"][:3], FREE["event"], FREE["segment"], FREE["fixture"])
