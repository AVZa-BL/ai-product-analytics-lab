#!/usr/bin/env python3
"""Check that coverage.md maps every item of the contract and the design to a task of final.json.

Usage: check_coverage.py [final.json] [coverage.md] [contract.md] [design.md]

The items are parsed from the contract and the design themselves, never from a list written
here: the headings of contract 2 to 10, the families of 3.4, the data checks of 6, the
parameters of 5, the rule rows and the word classes of 8.1 to 8.6, the claim kinds, the battery
and the known passes of 8.7 and 8.8, the cause kinds, predictions, actions, gate conditions and
blockers of 9, the fixtures of 1, the header keys and flags of 2, the items printed by code (10),
and for the design the headings of 5 to 13 and the nine steps of 12.

Each item must have a row in coverage.md (first column: the item in backticks; second column:
the task ids), every task id must exist in final.json, and for the items whose name is a word
of the plan (a check, a blocker, an action, a family, a rule id, a fixture, a key) the brief of
at least one mapped task must name it. The last printed line is "N errors, M warnings".
"""
import json
import re
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
REPO = P2 / 'base2' / 'analyst-iv-diagnose' / 'docs' / 'design'  # revision 8 of the design and contract (the repository still holds revision 7)
CONTRACT = REPO / '2026-12-02-analyst-iv-diagnose-contract.md'
DESIGN = REPO / '2026-12-02-analyst-iv-diagnose-design.md'

HEAD = re.compile(r'^(#{2,3}) (\d+(?:\.\d+)?)\.?\s+(.*)$')


def split_cells(line):
    """Cells of one markdown table row; a pipe inside a code span or escaped with a backslash does not split."""
    cells, cur, tick, i = [], '', False, 0
    line = line.strip()
    while i < len(line):
        ch = line[i]
        if ch == '\\' and i + 1 < len(line) and line[i + 1] == '|':
            cur += '|'
            i += 2
            continue
        if ch == '`':
            tick = not tick
        if ch == '|' and not tick:
            cells.append(cur.strip())
            cur = ''
        else:
            cur += ch
        i += 1
    cells.append(cur.strip())
    if cells and cells[0] == '':
        cells = cells[1:]
    if cells and cells[-1] == '':
        cells = cells[:-1]
    return cells


def tables(text):
    """(heading number, header cells, rows) for every markdown table; a row is its list of cells."""
    out, num, lines, i = [], '', text.split('\n'), 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if m:
            num = m.group(2)
        if lines[i].startswith('|') and i + 1 < len(lines) and re.match(r'^\|\s*:?-{3,}', lines[i + 1]):
            header = split_cells(lines[i])
            j, rows = i + 2, []
            while j < len(lines) and lines[j].startswith('|'):
                rows.append(split_cells(lines[j]))
                j += 1
            out.append((num, header, rows))
            i = j
            continue
        i += 1
    return out


def ticks(cell):
    return re.findall(r'`([^`]+)`', cell)


def sections(text):
    """number -> title for the headings of contract 2 to 10 (sections and subsections)."""
    out = {}
    for line in text.split('\n'):
        m = HEAD.match(line)
        if m and 2 <= int(m.group(2).split('.')[0]) <= 10:
            out[m.group(2)] = m.group(3).strip()
    return out


def contract_items(text):
    """group -> list of item keys, parsed from the contract."""
    g = {}
    g['section'] = list(sections(text))
    seen_kind_table = False
    for num, header, rows in tables(text):
        h0 = header[0].strip('` ').lower() if header else ''
        first = [r[0] for r in rows if r]
        if num == '3.4':
            g['family'] = [t for c in first for t in ticks(c)[:1]]
        elif num == '6':
            g['check'] = [ticks(c)[0] for c in first if ticks(c)]
        elif num == '5':
            g['parameter'] = [re.sub(r'`', '', c) for c in first]
        elif num == '9.1':
            g['cause'] = [ticks(c)[0] for c in first if ticks(c)]
        elif num == '9.2':
            g['prediction'] = [ticks(c)[0] for c in first if ticks(c)]
        elif num == '9.3':
            g['action'] = [ticks(c)[0] for c in first if ticks(c)]
        elif num == '9.4' and h0 == '#':
            g['condition'] = [c for c in first if c.isdigit()]
        elif num == '9.5':
            g['blocker'] = [ticks(c)[0] for c in first if ticks(c)]
        elif num in ('8.1', '8.2', '8.3', '8.4', '8.5', '8.6'):
            if h0 == 'kind':
                g['kind'] = [ticks(c)[0] for c in first if ticks(c)]
            else:
                g.setdefault('row', []).extend(re.sub(r'`', '', c) for c in first)
        elif num == '8.7':
            g['battery'] = first
        elif num == '8.8':
            g['known'] = first
        elif num == '1' and h0 == 'fixture':
            names = []
            for c in first:
                names += ticks(c)
            g['fixture'] = ['the case'] + names
        elif num == '2.1' and h0 == 'role':
            g['flag'] = [t for r in rows for t in ticks(r[1])[:1]]
        elif num == '2.2' and h0 == 'key':
            keys = []
            for c in first:
                prefix = ''
                for t in ticks(c):
                    if t.startswith('.'):
                        keys.append(prefix + t)
                    else:
                        keys.append(t)
                        prefix = t.split('.')[0] if '.' in t else ''
            g['key'] = keys
    return g


# the things contract 10 says code prints, with the words a brief may use for them (norm() form)
PRINTED = {
    'Mapping': ['mapping block'],
    'Data checks': ['checks table', 'data checks'],
    'Parameters': ['parameters table', 'parameters block'],
    'movement': ['movement table', 'tables of movement'],
    'usual range': ['range table', 'usual range'],
    'onset line': ['onset line', 'null rates'],
    'splits': ['split table', 'splits table', 'marginal'],
    'reversal line': ['reversal line'],
    'funnel': ['funnel table'],
    'retention': ['retention tables', 'retention table'],
    'installs': ['installs table'],
    'lifecycle': ['lifecycle table'],
    'events and relations': ['events table'],
    'evidence level': ['evidence level'],
    'chance count': ['chance count'],
    'looks line': ['looks line'],
    'named cause': ['named cause'],
    'gate line': ['gate line'],
    'fit line': ['fit line'],
    'support line': ['support line'],
    'data-needs line': ['data needs line'],
    'notice': ['notice'],
    'Not shown': ['not shown'],
    'Not supported': ['not supported'],
}


def section10(text):
    m = re.search(r'^## 10\. .*?$(.*)', text, re.S | re.M)
    return m.group(1) if m else ''


def design_sections(text):
    out = {}
    for line in text.split('\n'):
        m = HEAD.match(line)
        if m and m.group(1) == '##' and 5 <= int(m.group(2)) <= 13:
            out[m.group(2)] = m.group(3).strip()
    return out


def squash(s):
    s = s.replace('`', '').replace('*', '').replace('\u201c', '"').replace('\u201d', '"').replace('\u2019', "'")
    return re.sub(r'\s+', ' ', s).strip().lower()


def design_bodies(text):
    out, cur, buf = {}, None, []
    for line in text.split('\n'):
        m = HEAD.match(line)
        if m and m.group(1) == '##':
            if cur:
                out[cur] = squash('\n'.join(buf))
            cur = m.group(2) if 5 <= int(m.group(2)) <= 13 else None
            buf = []
        elif cur:
            buf.append(line)
    if cur:
        out[cur] = squash('\n'.join(buf))
    return out


def design_steps(text):
    """step number -> the text of its row in the table of design 12."""
    out = {}
    for num, header, rows in tables(text):
        if num == '12' and header and header[0] == 'Step':
            for r in rows:
                if r and r[0].isdigit():
                    out[r[0]] = ' | '.join(r)
    return out


def norm(s):
    return re.sub(r'[\s_\-]+', ' ', s.lower()).strip()


def mentions(item, group, text):
    """True when the brief text names the item (underscores, hyphens and spaces are alike)."""
    low = norm(text)
    if group == 'condition':
        n = int(item)
        for m in re.finditer(r'conditions?\s+((?:\d+(?:\s*(?:,|and|to|or|-)\s*)?)+)', text.lower()):
            nums = [int(x) for x in re.findall(r'\d+', m.group(1))]
            toks = re.findall(r'\d+|to|-', m.group(1))
            vals, k = set(), 0
            while k < len(toks):
                if toks[k].isdigit():
                    a = int(toks[k])
                    if k + 2 < len(toks) and toks[k + 1] in ('to', '-') and toks[k + 2].isdigit():
                        vals.update(range(a, int(toks[k + 2]) + 1))
                        k += 3
                        continue
                    vals.add(a)
                k += 1
            if n in vals or n in nums:
                return True
        return bool(re.search(r'\bcondition ' + str(n) + r'\b', low))
    if group == 'family':
        f = item.lower()
        word = re.search(r'(?<![a-z0-9_.])' + re.escape(f) + r'(?![a-z0-9_])', text.lower()) is not None
        return word and ('famil' in low or re.search(r'\b' + re.escape(f) + r'\.[a-z_]', text.lower()) is not None)
    if group == 'parameter':
        names = [n.strip() for n in re.split(r'[,]', item) if n.strip()]
        if item == 'L':
            return bool(re.search(r'\bL\b', text))
        return any(norm(n) in low for n in names)
    if group == 'row':
        base = item
        ids = re.findall(r'\bD\d+\b', item)
        words = re.sub(r'\(.*?\)', '', item).strip()
        cands = []
        if ids and re.match(r'^D\d+', item):
            cands.append(ids[0].lower())
        else:
            cands.append(norm(words))
            cands += [i.lower() for i in ids]
        if re.match(r'^D\d+', item):
            sub = item.split(',', 1)[1].strip() if ',' in item else ''
            if sub and 'conclusions' in item:
                sub = 'conclusions'
            if not sub and '(' in item:
                sub = re.search(r'\((.*?)\)', item).group(1)
            ok_id = re.search(r'(?<![A-Za-z0-9])' + re.escape(ids[0]) + r'(?![0-9])', text) is not None
            return ok_id
        return any(re.search(r'(?<![a-z0-9])' + re.escape(c) + r'(?![a-z0-9])', low) for c in cands)
    if group == 'battery' or group == 'known':
        tags = [t.strip() for t in item.split(',')]
        return all(re.search(r'(?<![A-Za-z0-9])' + re.escape(t) + r'(?![A-Za-z0-9])', text) for t in tags)
    if group == 'fixture':
        return norm(item) in low or ('`' + item + '`') in text
    if group == 'flag':
        return item in text
    if group == 'printed':
        return any(a in low for a in PRINTED[item])
    if group == 'key':
        k = item.split('.')[-1] if item.startswith('retention.') or item.startswith('players.') else item
        return norm(item) in low or norm(k) in low
    return norm(item) in low


def flat(task):
    return json.dumps(task, ensure_ascii=False)


def parse_coverage(path):
    """group title -> {item key: (set of task ids, row text)}"""
    out, cur = {}, None
    for line in Path(path).read_text(encoding='utf-8').split('\n'):
        if line.startswith('## '):
            cur = line[3:].strip()
            out[cur] = {}
        elif cur is not None and line.startswith('|'):
            cells = split_cells(line)
            if len(cells) >= 2 and cells[0].startswith('`') and cells[0].endswith('`'):
                key = cells[0][1:-1]
                out[cur][key] = (set(re.findall(r'\bT\d\d\b', cells[1])), line)
    return out


GROUPS = {   # item group -> the heading of its table in coverage.md
    'section': 'Contract sections 2 to 10',
    'family': 'Families (contract 3.4)',
    'check': 'Data checks (contract 6)',
    'parameter': 'Parameters (contract 5)',
    'row': 'Rule rows and word classes (contract 8.1 to 8.6)',
    'kind': 'Claim kinds (contract 8.3)',
    'battery': 'Battery (contract 8.7)',
    'known': 'Known passes (contract 8.8)',
    'cause': 'Cause kinds (contract 9.1)',
    'prediction': 'Predictions (contract 9.2)',
    'action': 'Actions (contract 9.3)',
    'condition': 'Gate conditions (contract 9.4)',
    'blocker': 'Blockers (contract 9.5)',
    'fixture': 'Fixtures (contract 1)',
    'flag': 'Flags (contract 2.1)',
    'key': 'Header keys (contract 2.2)',
    'printed': 'Printed by code (contract 10)',
    'dsection': 'Design sections 5 to 13',
    'dreq': 'Design requirements of sections 5 to 13',
    'dstep': 'Design section 12: steps',
    'dassert': 'Design section 12: assertions',
}
NO_MENTION = {'section', 'dsection', 'dreq', 'dstep', 'dassert'}


def check_examples(rows, tasks, ctext, errors):
    """Every example sentence of contract 8 is in exactly one row, and the brief of its task lists it."""
    m = re.search(r'\((\d+) sentences run', ctext)
    total = int(m.group(1)) if m else 0
    seen = {}
    for key, (ids, line) in rows.items():
        cells = split_cells(line)
        for n, t in re.findall(r'#(\d+) (T\d\d)', cells[4] if len(cells) > 4 else ''):
            n = int(n)
            if n in seen:
                errors.append(f'example #{n} is in rows `{seen[n]}` and `{key}`')
            seen[n] = key
            if t not in ids:
                errors.append(f'row `{key}`: example #{n} is run by {t}, which is not in its tasks')
            if t in tasks and not re.search(r'#' + str(n) + r' [A-Za-z0-9-]+ (?:Pass|Fail)', flat(tasks[t])):
                errors.append(f'row `{key}`: example #{n} is not in the brief of {t}')
    missing = [n for n in range(1, total + 1) if n not in seen]
    if not total:
        errors.append('the number of example sentences is not found in contract 1 (the parser is stale)')
    if missing:
        errors.append(f'example sentences in no row: {missing[:12]}{" ..." if len(missing) > 12 else ""}')
    return total


def check_quote_rows(rows, label, bodies, tasks, errors, per_unit_re, what):
    """Rows keyed '<unit>: <quote>': the quote must occur in that unit's text of the design; the tasks must exist."""
    units = set()
    for key, (ids, line) in rows.items():
        m = re.match(per_unit_re, key)
        if not m:
            errors.append(f'{label} `{key}` is not written as "{what}: quote"')
            continue
        unit, quote = m.group(1), m.group(2)
        units.add(unit)
        if unit not in bodies:
            errors.append(f'{label} `{key}`: the design has no {what} {unit}')
        elif squash(quote) not in bodies[unit]:
            errors.append(f'{label} `{key}`: the quote is not in {what} {unit} of the design')
        if not ids:
            errors.append(f'{label} `{key}` names no task')
        for i in ids:
            if i not in tasks:
                errors.append(f'{label} `{key}` names {i}, which is not a task')
    return units


def main(argv):
    final = Path(argv[1]) if len(argv) > 1 else P2 / 'final.json'
    cov = Path(argv[2]) if len(argv) > 2 else P2 / 'coverage.md'
    contract = Path(argv[3]) if len(argv) > 3 else CONTRACT
    design = Path(argv[4]) if len(argv) > 4 else DESIGN
    errors, warnings = [], []
    tasks = {t['id']: t for t in json.load(open(final))['tasks']}
    ctext, dtext = contract.read_text(encoding='utf-8'), design.read_text(encoding='utf-8')
    items = contract_items(ctext)
    sec10 = section10(ctext)
    items['printed'] = list(PRINTED)
    for p in PRINTED:
        if p.lower() not in sec10.lower():
            errors.append(f'printed item "{p}" is not in contract 10 (the list of this checker is stale)')
    items['dsection'] = list(design_sections(dtext))
    steps = design_steps(dtext)
    items['dstep'] = list(steps)
    bodies = design_bodies(dtext)
    covered = parse_coverage(cov)
    counts, n_examples = {}, 0
    for grp, title in GROUPS.items():
        rows = covered.get(title)
        if rows is None:
            errors.append(f'coverage.md has no table "{title}"')
            continue
        if grp in ('dassert', 'dreq'):
            continue
        want = items.get(grp, [])
        counts[grp] = len(want)
        if not want:
            errors.append(f'nothing parsed for group {grp} (the parser is stale)')
        for key in want:
            if key not in rows:
                errors.append(f'{grp} `{key}` is not mapped in "{title}"')
        for key in rows:
            if key not in want:
                warnings.append(f'{grp} `{key}` is in coverage.md but not in the contract or design')
        for key, (ids, line) in rows.items():
            if not ids:
                errors.append(f'{grp} `{key}` names no task')
            for i in ids:
                if i not in tasks:
                    errors.append(f'{grp} `{key}` names {i}, which is not a task of final.json')
            if key in want and ids and grp not in NO_MENTION:
                if not any(mentions(key, grp, flat(tasks[i])) for i in ids if i in tasks):
                    errors.append(f'{grp} `{key}`: no mapped task ({", ".join(sorted(ids))}) names it in its brief')
        if grp == 'row':
            n_examples = check_examples(rows, tasks, ctext, errors)
    rreq = covered.get(GROUPS['dreq'], {})
    units = check_quote_rows(rreq, 'design requirement', bodies, tasks, errors, r'^(\d+): (.+)$', 'section')
    for n in bodies:
        if n not in units:
            errors.append(f'design section {n} has no requirement row')
    arows = covered.get(GROUPS['dassert'], {})
    asteps = check_quote_rows(arows, 'design assertion', {k: squash(v) for k, v in steps.items()}, tasks, errors, r'^step (\d): (.+)$', 'step')
    for n in steps:
        if n not in asteps:
            errors.append(f'design 12 step {n} has no assertion row')
    print('items checked: ' + ', '.join(f'{k} {v}' for k, v in counts.items())
          + f', example sentences {n_examples}, design requirements {len(rreq)}, design assertions {len(arows)}')
    for w in warnings:
        print('warning:', w)
    for e in errors:
        print('error:', e)
    print(f'{len(errors)} errors, {len(warnings)} warnings')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
