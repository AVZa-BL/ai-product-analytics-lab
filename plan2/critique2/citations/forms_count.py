"""Check 3: counts of forms per word class in the committed contract 8.4, against the numbers the plan quotes (T20, T21, T30...)."""
import re, sys
sys.path.insert(0, '.')
from common import *
txt = CONTRACT.read_text().split('\n')
a = next(i for i, l in enumerate(txt) if l.startswith('### 8.4')); b = next(i for i, l in enumerate(txt) if l.startswith('### 8.5'))
rows = {}
for l in txt[a:b]:
    if l.startswith('| ') and not l.startswith('| Class') and not l.startswith('| ---'):
        c = [x.strip() for x in re.split(r'(?<!\\)\|', l.strip().strip('|'))]
        rows[c[0]] = c
def cnt(s):
    s = re.sub(r'^\*\*[^*]*\*\*;?', '', s)
    parts = re.split(r'[;:]\s*', s)
    return s
def forms(words, lemma=False):
    w = words.replace('**', '')
    if lemma:
        out = []
        for seg in re.split(r';', w):
            if ':' in seg: seg = seg.split(':', 1)[1] if seg.count(':') == 1 else seg.split(':', 1)[1]
            out += [x.strip() for x in seg.split(',') if x.strip()]
        return out
    return [x.strip() for x in w.split(',') if x.strip()]
for k, c in rows.items():
    print(k, '->', len(forms(c[1])))
# causal, via lemma table: each 'lemma: form, form' separated by ';'
caus = rows['Causal (D14)'][1]
tot = 0
for seg in caus.split(';'):
    seg = seg.strip()
    if ':' in seg:
        lem, fs = seg.split(':', 1)
        tot += len([x for x in fs.split(',') if x.strip()])
    else:
        tot += len([x for x in seg.split(',') if x.strip()])
print('causal forms (lemma table):', tot, 'lemmas', len(caus.split(';')))
d = rows['Direction (D6)'][1]
print('direction up/down forms:', [len(x.split(':')[1].split(',')) for x in d.split(';')])
v = rows['Verdict, proof, refutation, fit (D14, D15)'][1]
print('verdict class', len(v.replace('refutation:', '').replace('fit words:', '').replace(';', ',').split(',')))
cw = rows['Closed world (D12)'][1]
print(cw[:200])
# closed world: lemma 'name: form, form;' pairs. forms
body = cw.split('release content:', 1)[1]
lemmas = [s for s in re.split(r';', body)]
nl = 0; nf = 0
for seg in lemmas:
    for m in re.finditer(r'([A-Za-z ]+): ((?:[^:;]+?))(?=(?:, [A-Za-z ]+: )|;|$)', seg):
        pass
print('closed world raw length', len(body))
