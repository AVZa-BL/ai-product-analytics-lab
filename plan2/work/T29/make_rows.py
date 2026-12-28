import json, copy
ROOT = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2'
ex = json.load(open(ROOT + '/ground/oracle-reuse/data/examples.json'))
keys = ("id","ok","why","section","kind","text","cites","metric","windows","segment","event","age","cause_kind","predicts","check","action","expect","fixture","others","prior")
def oracle(i, **over):
    r = {k: copy.deepcopy(ex[i-1][k]) for k in keys}
    r.update(over)
    return r
M = 'relation|metric="Daily active players"|win="W1"|seg="platform=iOS"|ev="%s"|stat="%s"'
def pa(ev, params=('share_percent','duration_weeks')):
    return [f'event|ev="{ev}"|stat="description"', f'gate|ev="{ev}"|stat="state"', f'gate|ev="{ev}"|stat="unread"',
            M % (ev, 'overlaps'), M % (ev, 'overlaps_in_scope'), 'parameters|name="L"|stat="value"', 'coverage|stat="caveat"',
            *[f'parameters|name="{p}"|stat="list"' for p in params]]
ACQ = ['investigate', 'acquisition', 'read_source acquisition_calendar', 'platform=iOS']
CAMP = ['investigate', 'campaign', 'read_source marketing_calendar', 'platform=iOS']
EXPECT = {"metric": "Daily active players", "segment": "platform=iOS", "relation": "none", "within_days": "none", "share_percent": "10", "duration_weeks": "2"}
UNREAD = "partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read"
RC_TEXT = "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; " + UNREAD + "."
def rc(**over):
    r = dict(id="D16-order", ok=True, why="", section="recommendations", kind="hypothesis", text=RC_TEXT, cites=pa("ev5"),
             metric="Daily active players", windows="W1", segment="platform=iOS", event="ev5", age="none",
             cause_kind="release_content", predicts="segment_holds_movement", check="holdout", action="run_check",
             expect=copy.deepcopy(EXPECT), fixture="noretention", others=None, prior=[ACQ])
    r.update(over); return r
def fail(row, why, **over):
    return {**row, "ok": False, "why": why, **over}
FREE_TEXT = "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; " + UNREAD + "."
free = dict(id="D16-free", ok=True, why="", section="recommendations", kind="acts", text=FREE_TEXT,
            cites=[*pa("ev5"), M % ("ev5", "lag_start")], metric="Daily active players", windows="W1", segment="platform=iOS",
            event="ev5", age="none", cause_kind="release_content", predicts="none", check="none", action="product_action",
            expect=None, fixture="noretention", others=None, prior=[ACQ])
base = rc()
pass_rc = base
campaign = rc(id="D16-campaigns", fixture="campaign_logged",
              text=RC_TEXT.replace("2, 1", "3, 2"), prior=[ACQ, CAMP])
ev2_text = RC_TEXT.replace("iOS 3.4", "iOS 3.2").replace("2, 1", "3, 2")
pause = rc(id="D16-campaigns", ok=False, why="D16 the campaign has no product test", fixture="campaign_logged",
           text="Run a pause of iOS paid acquisition pause and read the move within 14 days; other listed events within 14 days of the onset: 3, 2 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and new players were not read.",
           cites=pa("ev7", ("within_days",)), event="ev7", cause_kind="campaign", predicts="new_players_move_with_movement",
           check="pause", expect={**EXPECT, "within_days": "14", "share_percent": "none", "duration_weeks": "none"},
           prior=[ACQ, CAMP, ['investigate', 'release_content', 'read_source release_notes', 'platform=iOS']])
rows = [
    oracle(130), oracle(132), oracle(133), oracle(135), oracle(136),
    oracle(155),
    fail(base, "D16 the event's gate entry is not cited", id="D16", cites=[c for c in base["cites"] if c != 'gate|ev="ev5"|stat="state"']),
    fail(base, "D16 condition 7", prior=[]),
    fail(base, "D16 condition 7", prior=[['investigate', 'acquisition', 'split_by platform', 'platform=iOS']]),
    fail(base, "D16 condition 7", prior=[['investigate', 'acquisition', 'read_source acquisition_calendar', 'platform=Android']]),
    fail(base, "D16 condition 7", prior=[[*ACQ, 'dropped']]),
    fail(base, "D16 condition 7", prior=[['investigate', 'acquisition', 'read_source release_notes', 'platform=iOS']]),
    fail(base, "D16 condition 7", prior=[['investigate', 'campaign', 'read_source acquisition_calendar', 'platform=iOS']]),
    campaign,
    fail(campaign, "D16 condition 7", prior=[ACQ]),
    fail(base, "D16 expect figure", id="D16-support", text=RC_TEXT.replace("10%", "20%")),
    fail(base, "D16 condition 5", id="D16", text=RC_TEXT.replace("the log may be incomplete; ", "")),
    fail(base, "D16 condition 6", id="D16", text=RC_TEXT.replace(", and retention was not read", "")),
    fail(base, "D16 condition 4", id="D16-closed", event="ev2", text=ev2_text, cites=pa("ev2")),
    pause,
    free,
    fail(free, "D16 free text", text=FREE_TEXT.replace("iOS 3.4 precedes the onset of iOS by 4 days", "iOS 3.4 shipped as the iOS fall began")),
    oracle(153),
]
# the oracle's rows as the harness reads them: ids, cites and fields exactly as exported
for r in rows: assert set(r) == set(keys), set(r) ^ set(keys)
out = ROOT + '/sandbox2/analyst-iv-diagnose/tests/data/rules/reasons.json'
open(out, 'w').write(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
print(len(rows), 'rows', sum(r['ok'] for r in rows), 'pass')
