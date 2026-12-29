import json, re, shutil, sys
P2 = sys.argv[1]
rep = json.load(open(f'{P2}/work/partial-i/report.json'))
rewritten = open(f'{P2}/work/partial-i/rewritten.md', encoding='utf-8').read()
done = []
for soft in rep['soft']:
    m = re.match(r'line \d+ \(task (T\d+),', soft)
    assert m, soft[:80]
    task = m.group(1)
    body = soft.split('\n')
    i = next(k for k, l in enumerate(body) if l.startswith('@@'))
    old, new = [], []
    for l in body[i+1:]:
        if l.startswith('-'):
            old.append(l[1:])
        elif l.startswith('+'):
            new.append(l[1:])
        elif l.startswith(' ') or l == '':
            old.append(l[1:]); new.append(l[1:])
        else:
            raise SystemExit('odd diff line: %r' % l)
    while old and old[-1] == '' : old.pop()
    while new and new[-1] == '' : new.pop()
    old_t, new_t = '\n'.join(old) + '\n', '\n'.join(new) + '\n'
    path = f'{P2}/sections/{task}.md'
    txt = open(path, encoding='utf-8').read()
    assert txt.count(old_t) == 1, (task, txt.count(old_t))
    assert new_t in rewritten, task
    shutil.copy(path, f'{P2}/work/patches/L34/{task}.md.before')
    open(path, 'w', encoding='utf-8').write(txt.replace(old_t, new_t))
    done.append((task, old[-1], new[-1]))
print(json.dumps(done, indent=1))
