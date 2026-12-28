import sys, csv, io
sys.path.insert(0, '.')
from common import *

hdr = open('case44/header.md').read().replace('basis: week_over_week', 'basis: day_vs_week_earlier').replace('aggregation: mean', 'aggregation: sum')
hdr = '\n'.join(l for l in hdr.split('\n') if not l.startswith(('current:', 'base:')))
FL = ['--current', '2026-11-29', '--base', '2026-11-22']
players = open('case44/players.csv').read().split('\n')
head, rows = players[0], [r for r in players[1:] if r]

def show(name, code, err, md, js=None, keys=('Data checks', 'Lifecycle', 'Not shown')):
    print('=====', name, 'exit', code, '|', err.strip().split('\n')[0][:300])
    for t in keys:
        s = section(md, t)
        if t == 'Data checks':
            s = '\n'.join(l for l in s.split('\n') if 'players tie-out' in l or l.startswith(('3 ', '4 ', '5 ', '2 ', '1 ', '0 ')))
        if t == 'Not shown':
            s = '\n'.join(l for l in s.split('\n') if any(k in l for k in ('identit', 'lifecycle', 'players', 'new_players')))
        print('--', t); print(s[:1800])

# (a) tie-out fails: remove 3 players from the current day
bad = [r for r in rows if not (r.endswith(',2026-11-29' + r[r.rfind(','):]) and False)]
cur_rows = [r for r in rows if r.split(',')[1] == '2026-11-29']
drop = set(cur_rows[:3])
p_a = head + '\n' + '\n'.join(r for r in rows if r not in drop) + '\n'
paths = variant('tie_fail', header=hdr, players=p_a)
show('tie_fail (3 players dropped on 11-29)', *run('tie_fail', paths, 'header', 'breakdown', 'changelog', 'players', flags=FL))

# (b) a day missing: no rows for 11-29 at all (current window)
p_b = head + '\n' + '\n'.join(r for r in rows if r.split(',')[1] != '2026-11-29') + '\n'
paths = variant('missing_current_day', header=hdr, players=p_b)
show('missing current day', *run('missing_current_day', paths, 'header', 'breakdown', 'changelog', 'players', flags=FL))

# (b2) base day missing
p_b2 = head + '\n' + '\n'.join(r for r in rows if r.split(',')[1] != '2026-11-22') + '\n'
paths = variant('missing_base_day', header=hdr, players=p_b2)
show('missing base day', *run('missing_base_day', paths, 'header', 'breakdown', 'changelog', 'players', flags=FL))

# (c) basis offering no lifecycle: week_over_week mean + players
paths = variant('wow_players')
show('week_over_week mean with players', *run('wow_players', paths, 'header', 'brief', 'breakdown', 'changelog', 'players'))
