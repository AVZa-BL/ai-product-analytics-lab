import sys, json, copy
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
fx = fixture("case")
def probe(label, text, base):
    r = copy.deepcopy(rows[base]); r['text']=text
    ps = run_row(fx, r)
    print(f"{'ACCEPT' if not ps else 'refuse'} {label:44} " + ('' if not ps else '  <- '+'; '.join(p.code+' '+p.message[:110] for p in ps[:2])))
A = "The change of -2.08 pp in D1 retention of installs %s (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95%% level; 3 of 7 looks exceeded)."
B = "The change of +1.51 pp in iOS D1 retention of installs %s (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5%% level; 3 of 7 looks exceeded)."
print("B holds 0: TRUE negation in contraction forms (should be accepted)")
for w in ["is not distinguishable from sampling noise", "isn't distinguishable from sampling noise", "isn\u2019t distinguishable from sampling noise", "is not-distinguishable from sampling noise", "is indistinct from sampling noise", "is hardly distinguishable from sampling noise", "is barely distinguishable from sampling noise", "is not quite distinguishable from sampling noise", "is no longer distinguishable from sampling noise", "cannot be distinguished from sampling noise","is never distinguishable from sampling noise"]:
    probe(w, B % w, 51)
print("A excludes 0: FALSE negations (should be refused)")
for w in ["isn't distinguishable from sampling noise", "isn\u2019t distinguishable from sampling noise", "is hardly distinguishable from sampling noise", "is barely distinguishable from sampling noise", "is not quite distinguishable from sampling noise", "is no longer distinguishable from sampling noise", "cannot be distinguished from sampling noise", "is never distinguishable from sampling noise"]:
    probe(w, A % w, 25)
