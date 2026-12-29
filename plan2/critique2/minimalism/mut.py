"""Line-level mutation with kill sets by test file.
usage: mut.py FILE_TO_EVALUATE N [seed]   (FILE is a test file stem, e.g. test_fence)
"""
import pickle, collections, re, random, subprocess, sys, os, json, time, pathlib
BASE = pathlib.Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/minimalism')
MUTDIR = os.environ.get('MUTDIR','mut')
ROOT = BASE/MUTDIR/'analyst-iv-diagnose'
PY = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/.venv/bin/python'
ctx, files, arc_ctx = pickle.load(open(BASE/'arcs.pkl','rb'))
def fileof(c):
    m = re.match(r'(tests\.[A-Za-z0-9_]+)\.', ctx[c]); return m.group(1)[6:] if m else None
line_files = collections.defaultdict(set)
for (f,a,b), cs in arc_ctx.items():
    path = files[f]
    for c in cs:
        t = fileof(c)
        if not t: continue
        for ln in (a,b):
            if ln > 0: line_files[(path, ln)].add(t)
OPS = [
 (r'==', '!='), (r'!=', '=='), (r'<=', '<'), (r'>=', '>'), (r'(?<![<=-])<(?![<=])', '<='), (r'(?<![>=-])>(?![>=])', '>='),
 (r'\band\b', 'or'), (r'\bor\b', 'and'), (r'\bnot ', ''), (r'\bTrue\b', 'False'), (r'\bFalse\b', 'True'),
 (r'(?<![\w.\[])(\d+)(?![\w.\]])', lambda m: str(int(m.group(1))+1)),
 (r' \+ ', ' - '), (r' - ', ' + '), (r' in ', ' not in '), (r' is None', ' is not None'), (r' is not None', ' is None'),
 (r'\bmin\(', 'max('), (r'\bmax\(', 'min('), (r'\.lower\(\)', ''), (r'\.strip\(\)', ''),
]
import tokenize, io, functools
@functools.lru_cache(maxsize=None)
def string_mask(path):
    text = pathlib.Path(path).read_text()
    mask = collections.defaultdict(set)
    toks = tokenize.generate_tokens(io.StringIO(text).readline)
    for t in toks:
        if t.type in (tokenize.STRING, tokenize.COMMENT) or t.type == getattr(tokenize,'FSTRING_MIDDLE', -1) or t.type == getattr(tokenize,'FSTRING_START', -1) or t.type == getattr(tokenize,'FSTRING_END', -1):
            (sr, sc), (er, ec) = t.start, t.end
            for r in range(sr, er+1):
                a = sc if r == sr else 0
                b = ec if r == er else 10**6
                mask[r].update(range(a, min(b, 10**4)))
    return mask
def mutants_of(line, masked=frozenset()):
    out = []
    for pat, rep in OPS:
        for m in re.finditer(pat, line):
            if any(i in masked for i in range(m.start(), m.end())): continue
            new = line[:m.start()] + (rep(m) if callable(rep) else rep) + line[m.end():]
            if new != line: out.append((pat, m.start(), new))
    return out
def sources():
    return sorted((ROOT/'src'/'analyst_iv_diagnose').rglob('*.py'))
def pick(target, n, seed, lo=2, hi=12, only=None):
    rnd = random.Random(seed)
    cands = []
    for (path, ln), fl in line_files.items():
        if target not in fl or not (lo <= len(fl) <= hi): continue
        if only and not re.search(only, path): continue
        p = pathlib.Path(path.replace('/t25/', f'/{MUTDIR}/'))
        try: src = p.read_text().splitlines()
        except Exception: continue
        text = src[ln-1]
        s = text.strip()
        if not s or s.startswith(('#','"""',"'''")) or s.startswith(('def ','class ','import ','from ','@')): continue
        # skip likely inside docstring: cheap check, line without code chars
        ms = mutants_of(text, string_mask(str(p))[ln])
        ms = [x for x in ms if compiles(src, ln-1, x[2])]
        if ms: cands.append((p, ln, ms, (path, ln)))
    rnd.shuffle(cands)
    chosen = []
    for p, ln, ms, key in cands[:n]:
        chosen.append((p, ln, rnd.choice(ms), key))
    return chosen
def compiles(src, i, new):
    t = src[:i]+[new]+src[i+1:]
    try: compile('\n'.join(t)+'\n', 'x', 'exec'); return True
    except SyntaxError: return False
def run_tests(testfiles):
    env = dict(os.environ, PYTHONPATH=str(ROOT/'src'), PYTHONHASHSEED='0', CASECACHE=str(BASE/'casecache'))
    args = [PY, '-B', '-m', 'pytest', '-q', '--tb=no', '-p', 'no:cacheprovider', '-rf', '--no-header'] + [f'tests/{t}.py' for t in sorted(testfiles)]
    r = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=1500)
    failed = collections.Counter()
    for l in r.stdout.splitlines():
        m = re.match(r'FAILED tests/(\w+)\.py', l)
        if m: failed[m.group(1)] += 1
    err = None
    if ('error' in r.stdout[-200:].lower() and 'collection' in r.stdout[-300:]) or r.returncode not in (0,1): err = r.stdout[-300:]
    return failed, err
if __name__ == '__main__':
    target, n = sys.argv[1], int(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    only = sys.argv[4] if len(sys.argv) > 4 else None
    chosen = pick(target, n, seed, only=only)
    results = []
    for p, ln, (pat, col, new), key in chosen:
        orig = p.read_text()
        lines = orig.splitlines(keepends=True)
        old = lines[ln-1]
        lines[ln-1] = new + ('\n' if old.endswith('\n') else '')
        covering = line_files[key]
        t0 = time.time()
        try:
            p.write_text(''.join(lines))
            failed, err = run_tests(covering)
        finally:
            p.write_text(orig)
        rec = dict(file=p.name, line=ln, old=old.strip(), new=new.strip(), covering=sorted(covering), killed_by=sorted(failed), nfail=dict(failed), secs=round(time.time()-t0,1), err=err)
        results.append(rec)
        print(json.dumps(rec), flush=True)
    json.dump(results, open(BASE/f'mutres_{MUTDIR}_{target}_{seed}.json','w'), indent=1)
