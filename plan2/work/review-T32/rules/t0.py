from lib import *
base = [r for r in rows("frames") if r["id"]=="D13" and r["ok"]][0]
print(json.dumps(base, indent=1)[:1500])
show("base", base, True)
