import sys, copy, json
sys.path.insert(0,"copy")
from tests import recipes, rules_harness as h
from tests.case_data import file_set
rows = h.load_rows()
row = next(r for k,r in rows.items() if r['id']=='D16-free' and r['ok'] and r['fixture']=='noretention' and not any('installs' in c for c in r['cites']))
def named(newname):
    def make():
        def edit(t):
            assert "iOS 3.4: new tutorial" in t
            return t.replace("iOS 3.4: new tutorial", f"{newname}: new tutorial")
        return recipes.Data(files=recipes.edited(file_set("B"), "changelog", edit, recipes._folder()) if False else __import__('tests.case_data',fromlist=['edited']).edited(file_set("B"), "changelog", edit, recipes._folder()) )
    return make
def drop_rr(d):  # no retention/players like noretention
    return d
import functools
def run_with(name):
    key = "x_"+name
    base = recipes._noretention
    def make():
        from tests.case_data import edited
        files = {r:p for r,p in file_set("B").items() if r not in ("retention","players")}
        files = edited(files, "changelog", lambda t: t.replace("iOS 3.4: new tutorial", f"{name}: new tutorial"), recipes._folder())
        return recipes.Data(files=files)
    recipes.DATA[key] = make if hasattr(recipes.DATA, "__setitem__") else None
    r = copy.deepcopy(row); r["fixture"] = key
    r["text"] = r["text"].replace("iOS 3.4", name)
    probs = h.run(r)
    return [f"{p.code} {p.message[:160]}" for p in probs]
for name in ["iOS 3.4", "iOS 3.4 onboarding", "iOS 3.4 to improve onboarding", "iOS 3.4 hotfix that crashes"]:
    print(name, "->", run_with(name))
