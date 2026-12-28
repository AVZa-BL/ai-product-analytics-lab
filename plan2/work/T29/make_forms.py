import json
ROOT = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2'
lists = json.load(open(ROOT + '/ground/oracle-reuse/data/each_form_lists.json'))
ft = [r for r in lists if r['class'] == 'free_text_marker']
assert len(ft) == 32
M = 'relation|metric="Daily active players"|win="W1"|seg="platform=iOS"|ev="ev5"|stat="%s"'
cites = ['event|ev="ev5"|stat="description"', 'gate|ev="ev5"|stat="state"', 'gate|ev="ev5"|stat="unread"', M % 'overlaps', M % 'overlaps_in_scope',
         'parameters|name="L"|stat="value"', 'coverage|stat="caveat"', 'parameters|name="share_percent"|stat="list"', 'parameters|name="duration_weeks"|stat="list"', M % 'lag_start']
rest = ("; iOS 3.4 precedes the onset of iOS by 4 days; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; "
        "partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.")
context = "Roll back iOS 3.4 for iOS players {form} the iOS fall" + rest
frames = {"free_text_marker": {
    "why": "D16 free text", "section": "recommendations", "kind": "acts", "segment": "platform=iOS", "event": "ev5",
    "cause_kind": "release_content", "action": "product_action", "fixture": "noretention", "cites": cites,
    "metric": "Daily active players", "windows": "W1", "context": context, "prior": [["investigate", "acquisition", "read_source acquisition_calendar", "platform=iOS"]]}}
assert all(r['context'] == "Roll back iOS 3.4 for iOS players {form} the iOS fall" for r in ft)
forms = [{"class": "free_text_marker", "form": r['form']} for r in ft]
head = json.dumps({"frames": frames}, indent=1, ensure_ascii=False)[:-2]  # drop the closing "\n}"
out = head + ',\n "forms": [\n' + ",\n".join("  " + json.dumps(f, ensure_ascii=False) for f in forms) + "\n ]\n}\n"
json.loads(out)
open(ROOT + '/sandbox2/analyst-iv-diagnose/tests/data/forms/act_markers.json', 'w').write(out)
print(len(forms))
