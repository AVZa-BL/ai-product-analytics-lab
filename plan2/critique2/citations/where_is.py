"""Reproducer for the wrong-section citations: print the committed section(s) of the contract and of the design that hold a string
(or say that none does). Usage: python3 where_is.py"""
import re, sys
sys.path.insert(0, '.')
from common import *
def holders(path, needle):
    lines = path.read_text().split('\n'); h = None; out = []
    for l in lines:
        m = re.match(r'#{2,3} ([\d.]+)', l)
        if m: h = m.group(1)
        if needle in l: out.append(h)
    return sorted(set(out), key=lambda x: [int(p) for p in x.strip('.').split('.')] if x else [0])
CHECKS = [
 ('CIT-04 the eight pause words ("halted")', 'contract', 'halted', 'plan T15 cites contract 9.1, 9.2 and 8.4 (L25089)'),
 ('CIT-04 the word "suspended"', 'contract', 'suspended', ''),
 ('CIT-05 notice beside "free-text `product_action`"', 'contract', 'beside each free-text `product_action` its **notice**', 'plan T28 L67369 says contract 10 says kind `acts`'),
 ('CIT-05 "kind `acts`" with the notice', 'contract', 'every recommendation is', ''),
 ('CIT-06 "500 for a `coincides` sentence with the frame F4"', 'contract', '500 for a `coincides` sentence with the frame F4', 'plan L4583 / L27559: "names a lag"'),
 ('CIT-06 frame F3 names the lag', 'contract', '**F3** `precedes the onset of <series> by <N> days`', ''),
 ('CIT-10 figure 37.50', 'design', '37.50', 'plan T33 L87695, T34 L89598 cite design 11'),
 ('CIT-10 figure 3.92', 'design', '3.92', ''),
 ('CIT-10 figure 49.40', 'design', '49.40', ''),
 ('CIT-10 D17 in verify_gates', 'design', 'D7, D8, D17, D18', 'plan T23 L44452: "not read here (design 8)"'),
 ('CIT-01 "165" in the contract', 'contract', '165 sentences run', 'plan Q1: "the contract\'s two statements"'),
 ('CIT-01 "165" in the design', 'design', '165', 'plan Q1: "the contract and the design each get one edit"'),
 ('CIT-03 "Every parameter is printed in the `parameters` entries"', 'contract', 'Every parameter is printed in the `parameters` entries', 'plan Refinements L115706: "The contract does not say which rows ..."'),
]
for name, doc, needle, note in CHECKS:
    p = CONTRACT if doc == 'contract' else DESIGN
    n = sum(l.count(needle) for l in p.read_text().split('\n'))
    print(f'{name}: committed {doc} section(s) {holders(p, needle)} ({n} occurrence lines/matches)  {note}')
