"""Every 'Committed:' quotation of the Refinements part must occur verbatim in the committed file it names."""
import re, sys
sys.path.insert(0, '.')
from common import *
design = DESIGN.read_text(encoding='utf-8')
contract = CONTRACT.read_text(encoding='utf-8')
def norm(s):
    return re.sub(r'\s+', ' ', s.replace('\u201c', '"').replace('\u201d', '"').replace('\u2019', "'")).strip()
D, C = norm(design), norm(contract)
start = next(i for i, l in enumerate(plan_lines) if l.startswith('## Refinements of the design spec'))
end = next(i for i in range(start+1, len(plan_lines)) if plan_lines[i].startswith('## ') )
bad = 0; total = 0
for i in range(start, end):
    l = plan_lines[i]
    for m in re.finditer(r'(?:\*Committed:\*|;)\s*(design|contract) (\d+(?:\.\d+)?): \u201c(.*?)\u201d', l):
        doc, sec, q = m.groups()
        total += 1
        text = D if doc == 'design' else C
        q2 = norm(q)
        # a quote may contain ellipses or '|' for table cell joins; test directly
        ok = q2 in text
        # check section
        h = (design_h if doc == 'design' else contract_h)
        where = None
        if ok:
            # find the section the quote sits in
            src = (design if doc == 'design' else contract).split('\n')
            cur = None
            for sl in src:
                mm = re.match(r'^#{2,3} (\d+(?:\.\d+)?)\.? ', sl)
                if mm: cur = mm.group(1)
                if q2 in norm(sl):
                    where = cur; break
        print(f"L{i+1} {doc} {sec}: {'OK' if ok else 'NOT FOUND'} (found in section {where}) :: {q[:110]}")
        if not ok or where != sec: bad += 1
print(total, 'quotes;', bad, 'problems')
