"""E1: the owned ledger against the cases that matter. Uses the reference tree's owned modules."""
import json
from dataclasses import fields, replace

from analyst_iv_diagnose.ledger import Entry, Fact, Ledger, build_ledger, is_entry_id

def fact(i, **kw):
    base = dict(label=f"L{i}", text=str(i), file="a.csv", location=f"C{i}", trust="parsed",
                value=float(i), unit="percent")
    base.update(kw)
    return Fact(**base)

parsed = build_ledger([fact(i) for i in range(1, 4)])
print("ids", [e.id for e in parsed])

# computed families appended, then withhold, then gate entries appended (diagnose.py:155-158)
computed = parsed.extended([fact(4, trust="computed", file="analyst-iv-diagnose"),
                            fact(5, trust="computed", file="analyst-iv-diagnose", unit=None)])
held = computed.withhold(["E2", "E5"])
gated = held.extended([fact(6, trust="computed", file="analyst-iv-diagnose", text="beyond_all", value=None, unit=None)])
print("ids after gate", [e.id for e in gated])
print("original untouched:", [(e.id, e.withheld, e.text) for e in parsed])
print("held E2:", held.get("E2"))
print("gated keeps E2 withheld:", gated.get("E2").withheld, repr(gated.get("E2").text), gated.get("E2").value, gated.get("E2").unit)
print("gated keeps E1 intact:", gated.get("E1") == parsed.get("E1"))
print("held still has 5 entries:", len(held), "gated 6:", len(gated), "computed 5:", len(computed))
# idempotent / empty
print("withhold twice equal:", held.withhold(["E2"]).entries == held.entries)
print("withhold [] equal:", held.withhold([]).entries == held.entries)
print("extended [] equal:", held.extended([]).entries == held.entries)
try:
    held.withhold(["E99"])
except ValueError as e:
    print("unknown id ->", e)
# render
print(gated.render())
# to_json shape
rows = gated.to_json()
print("json keys:", list(rows[0].keys()))
text = json.dumps(rows, ensure_ascii=True, allow_nan=False)
print("json ok", len(text))
# the field set of Entry vs the JSON keys
print("Entry fields:", [f.name for f in fields(Entry)])
# entries are frozen
try:
    gated.get("E1").text = "x"
except Exception as e:
    print("frozen:", type(e).__name__)
# ledger itself is not frozen
gated.entries = ()
print("Ledger.entries assignable (not frozen); _by_id stale:", len(gated), len(gated._by_id), gated.get("E1") is not None)
# ids not in order
try:
    Ledger([replace(parsed.get("E2"))])
except ValueError as e:
    print("out of order ->", e)
# `in` with non-str
print("1 in ledger:", 1 in parsed, "None in:", None in parsed, "['E1'] in:", ["E1"] in parsed if False else "skipped (unhashable raises TypeError)")
try:
    ["E1"] in parsed
except TypeError as e:
    print("unhashable in -> TypeError", e)
# id forms
print([is_entry_id(t) for t in ("E1", "E12", "E0", "E012", "e1", "E 1", "E1\n")])
# a withheld ledger fed to extended with a Fact built from a withheld entry's data
# NaN: Fact refuses; Entry (built by hand) does not
try:
    fact(9, value=float("nan"))
except ValueError as e:
    print("Fact NaN ->", str(e)[:60])
bad = Ledger([Entry(id="E1", label="", text="x", value=float("nan"), unit=None, file="f", location="l", trust="parsed")])
try:
    json.dumps(bad.to_json(), allow_nan=False)
except ValueError as e:
    print("hand-built Entry with NaN reaches to_json; allow_nan=False refuses:", e)
# lone surrogate in text
sur = build_ledger([fact(1, text="a\ud800b")])
try:
    json.dumps(sur.to_json(), ensure_ascii=False).encode("utf-8")
except UnicodeEncodeError as e:
    print("ensure_ascii=False + lone surrogate cannot be written:", type(e).__name__)
print("ensure_ascii=True ok:", json.dumps(sur.to_json())[:60])
