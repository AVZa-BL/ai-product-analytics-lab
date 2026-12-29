import sys, json, copy
sys.path.insert(0,'.')
from lib import *
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
fx = fixture("case")
def probe(label, text, base):
    r = copy.deepcopy(rows[base]); r['text']=text
    ps = run_row(fx, r)
    print(f"{'ACCEPT' if not ps else 'refuse'} {label:34} {text[60:200]!r}" + ('' if not ps else '  <- '+'; '.join(p.code+' '+p.message[:70] for p in ps[:2])))
# row 25: interval -3.92..-0.24 excludes 0 (change -2.08); row 51: iOS +1.51, interval -1.54..+4.56 holds 0
A = "The change of -2.08 pp in D1 retention of installs %s (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95%% level; 3 of 7 looks exceeded)."
B = "The change of +1.51 pp in iOS D1 retention of installs %s (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5%% level; 3 of 7 looks exceeded)."
print("A: interval excludes 0 (the true word is distinguishable); falsely say it is noise")
for w in ["is not distinguishable from sampling noise", "isn't distinguishable from sampling noise", "is within sampling error", "is due to chance", "is only chance", "is indistinguishable from noise", "could be noise", "is noise", "cannot be told from noise", "is not a real change", "is compatible with no change", "includes zero", "is not different from zero"]:
    probe(w, A % w, 25)
print("B: interval holds 0; falsely say it is distinguishable or excludes zero")
for w in ["is distinguishable from sampling noise", "is detectable above sampling noise", "is distinguishable from chance", "excludes zero", "is different from zero", "is beyond sampling error", "cannot be explained by chance", "is a real change", "is not due to chance", "is clearly above noise", "is statistically significant", "is significant"]:
    probe(w, B % w, 51)
