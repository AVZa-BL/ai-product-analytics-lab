import json, sys
sys.path.insert(0, '.')
import exper
CP = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T32/tests/copy'
EV = 'tests/test_events.py'
CHANCE = [f'{EV}::test_the_chance_count_slides_the_window_over_the_fourteen_days',
          f'{EV}::test_with_no_event_in_the_window_every_day_counts',
          f'{EV}::test_only_a_series_with_an_onset_that_is_a_date_has_candidates_and_in_the_order_given']
LEVEL = [f'{EV}::test_the_evidence_level_is_1_only_when_the_event_is_in_the_window_and_its_scope_moved']
RELEASE = [f'{EV}::test_a_release_in_the_week_of_the_onset_is_in_the_window_and_its_scope_moved']
ALL0 = CHANCE + LEVEL + RELEASE + [f'{EV}::test_the_coverage_caveat_is_the_text_of_the_standing_blocker']
files = [EV, 'tests/test_changelog.py']
res = []
def go(label, edits, deselect, args=files):
    r = exper.run(CP, edits, args, deselect)
    res.append({'label': label, 'deselected': [d.split('::')[-1][:50] for d in deselect], **r})
    print(label, '->', r.get('summary'), [f.split('::')[-1][:60] for f in r.get('failed', [])], r.get('why', ''), flush=True)
# own mutations of candidates(): each run (a) with everything, (b) with the zero-first-catcher tests of T26 deselected
MUT = {
 'at-least becomes more-than': [('events.py', 'for event in events) >= len(listed) for d in days', 'for event in events) > len(listed) for d in days', 1)],
 'sliding window is 14 days not 15': [('events.py', 'sum(_meets(event, d - _L, d) for event in events) >= len(listed)', 'sum(_meets(event, d - _L + timedelta(days=1), d) for event in events) >= len(listed)', 1)],
 'sliding window is 16 days': [('events.py', 'sum(_meets(event, d - _L, d) for event in events) >= len(listed)', 'sum(_meets(event, d - _L - timedelta(days=1), d) for event in events) >= len(listed)', 1)],
 'days checked skip the first day': [('events.py', 'days = DateRange(first=windows.base.first, last=windows.current.last).dates()', 'days = DateRange(first=windows.base.first, last=windows.current.last).dates()[1:]', 1)],
 'on-onset-day counts the day before too': [('events.py', 'n_on_onset_day=sum(_meets(event, day, day) for event in events),', 'n_on_onset_day=sum(_meets(event, day - timedelta(days=1), day) for event in events),', 1)],
 'series without date not skipped is impossible; order reversed': [('events.py', 'for seg, onset in onsets.items():', 'for seg, onset in reversed(list(onsets.items())):', 1)],
 'level needs only in_window': [('events.py', 'return 1 if relation.in_window == "yes" and relation.scope_moved == "yes" else 0', 'return 1 if relation.in_window == "yes" else 0', 1)],
 'level needs either': [('events.py', 'return 1 if relation.in_window == "yes" and relation.scope_moved == "yes" else 0', 'return 1 if relation.in_window == "yes" or relation.scope_moved == "yes" else 0', 1)],
 'level counts cannot_say as moved': [('events.py', 'return 1 if relation.in_window == "yes" and relation.scope_moved == "yes" else 0', 'return 1 if relation.in_window == "yes" and relation.scope_moved != "no" else 0', 1)],
}
which = sys.argv[1:]
for label, edits in MUT.items():
    if which and not any(w in label for w in which): continue
    go(label + ' | ALL TESTS', edits, [])
    go(label + ' | 5 TESTS REMOVED', edits, ALL0)
json.dump(res, open('batch1.json', 'w'), indent=1)
