import json, re, sys
sys.path.insert(0, ".")
import build
R = json.load(open(build.OUT))
meta = json.load(open("meta.json"))["meta"]
bad = 0
for r, m in zip(R, meta):
    it = build.ITEMS[m["item"]]
    raw = it["raw"]
    # ok / why
    assert r["ok"] == (it["pf"] == "P"), r["cell"]
    if not r["ok"]:
        assert r["why"] == raw.rsplit(" — ", 1)[1], (r["cell"], r["why"])
    else:
        assert r["why"] == ""
    # printed text equals record text for full / "as in" items
    mm = re.match(r"^“(.*?)” \(", raw, re.S)
    if mm and not m["derived"] or (mm and raw.startswith("“")):
        pt = mm.group(1)
        if r["text"] != pt:
            print("TEXT DIFF", r["cell"], repr(pt[:60]), repr(r["text"][:60])); bad += 1
    assert r["line"] == it["line"]
    assert r["row"].endswith(it["row"])
print("verified", len(R), "records; text diffs", bad)
