import json

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"


FORMAT = {}


def load(t):
    f = f"{P}/status/{t}.result.json"
    raw = open(f, encoding="utf-8").read()
    d = json.loads(raw)
    for ea in (False, True):
        for nl in ("\n", ""):
            if json.dumps(d, indent=1, ensure_ascii=ea) + nl == raw:
                FORMAT[f] = (ea, nl)
                return f, d
    raise AssertionError(f"{t}: format differs")


def save(f, d):
    ea, nl = FORMAT[f]
    open(f, "w", encoding="utf-8").write(json.dumps(d, indent=1, ensure_ascii=ea) + nl)


def sub(items, i, old, new):
    assert items[i].count(old) == 1, (i, old[:60], items[i].count(old))
    items[i] = items[i].replace(old, new)


f, d = load("T04")
assert d["collected_tests"] == 184
d["collected_tests"] = 179
sub(d["unverified"], 3, "through build_windows and earlier_windows, which shift back", "through build_windows, which shifts back")
sub(d["cuts"], 1, "the windows and earlier-windows tests make the shifts by days", "the windows tests make the shifts by days")
sub(d["cuts"], 7, "two weekday-count rows (a week from a Tuesday, two whole weeks); the request for no earlier window; ", "")
assert d["notes_for_later_tasks"][4].startswith("earlier_windows(windows, n) gives n DateRange values")
del d["notes_for_later_tasks"][4]
save(f, d)

f, d = load("T07")
sub(d["deviations_from_task"], 2, "(T15), gates.CONDITION_TEXTS (T28) and computed_table.total_ranges (T14)", "(T15) and computed_table.total_ranges (T14)")
sub(d["deviations_from_task"], 5, "label_of(location, windows=...) does not read windows (the words of a window are the same for every pair of dates) and, given only a location, cannot tell",
    "label_of(location), given only a location, cannot tell")
save(f, d)

f, d = load("T15")
assert d["collected_tests"] == 57
d["collected_tests"] = 56
sub(d["deviations_from_task"], 1, "fits_of_event, rivals, distinguishing and CONDITION_TEXTS are left to T28", "fits_of_event, rivals and distinguishing are left to T28")
sub(d["notes_for_later_tasks"], 0, "add fits_of_event, rivals, distinguishing, CONDITION_TEXTS, the gate facts", "add fits_of_event, rivals, distinguishing, the gate facts")
save(f, d)

f, d = load("T22")
sub(d["deviations_from_task"], 2, "KIND_RULES is kept exactly as the scaffold defines it (the typed fields each kind may fill) and nothing reads it; the cite rules",
    "the table of the typed fields that each kind may fill is not carried, since no check would read it; the cite rules")
sub(d["notes_for_later_tasks"], 3, "and no check reads KIND_RULES yet: use it in D15/D16 or delete it at cleanup.", "and no check reads the typed fields that each kind may fill (D15/D16 would).")
save(f, d)

f, d = load("T23")
assert d["notes_for_later_tasks"][2] == "verify_binding.KIND_RULES (T22) is defined and read by nothing."
del d["notes_for_later_tasks"][2]
save(f, d)

f, d = load("T28")
item = d["contract_changes"][1]
assert item["name"] == "new public names"
assert item["now"].startswith("gates.CONDITION_TEXTS, gates.product_test_state")
item["now"] = item["now"].replace("gates.CONDITION_TEXTS, ", "", 1)
sub(d["notes_for_later_tasks"], 0, "T29 reads Condition texts (gates.CONDITION_TEXTS, EventGate.conditions)", "T29 reads Condition texts (EventGate.conditions)")
save(f, d)
print("records done")
