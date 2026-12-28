import json, sys
M = "Daily active players"
sing = {
    "why": "D13 singling-out word", "section": "reasons", "kind": "hypothesis",
    "segment": "platform=iOS", "event": "ev5", "cause_kind": "release_content",
    "predicts": "segment_holds_movement", "check": "read_source release_notes",
    "cites": [
        'event|ev="ev5"|stat="description"',
        'relation|metric="Daily active players"|win="W1"|seg="platform=iOS"|ev="ev5"|stat="in_window"',
        'coverage|stat="caveat"',
        'split|metric="Daily active players"|win="W1"|dim="platform"|seg="platform=iOS"|stat="own_change_pct"',
    ],
    "metric": M, "windows": "W1",
}
absent = {
    "why": "D13 absence form", "section": "coincides", "kind": "describes",
    "segment": "platform=iOS",
    "cites": [
        'range|metric="Daily active players"|win="W1"|seg="platform=iOS"|stat="onset"',
        'coverage|stat="caveat"',
        'coverage|stat="events_listed"',
    ],
    "metric": M, "windows": "W1",
}
SING = "The {form} release in the window, iOS 3.4, is one hypothesis for the iOS fall of -12.07%."
ABS = "{Form} is dated on 2026-11-23, the onset of iOS daily active players."
forms = [{"class": "singling_out", "form": f, "context": SING} for f in
         ("only", "sole", "single", "alone", "no other", "uniquely", "unique", "lone")]
forms += [{"class": "absence_forms", "form": f, "context": ABS} for f in
          ("no listed event", "no listed events", "no event", "no events", "none of the listed",
           "nothing in the log", "the log has no", "no logged")]
head = json.dumps({"frames": {"singling_out": sing, "absence_forms": absent}}, indent=1)
head = head[: head.rindex("\n}")]
lines = ",\n".join("  " + json.dumps(f) for f in forms)
sys.stdout.write(head + ',\n "forms": [\n' + lines + "\n ]\n}\n")
