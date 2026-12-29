from p15 import *
exec(open("p17.py").read().split("H = {")[0].split("from p15 import *")[1])
r = go2("paren2", "(a)")
res, md, js, rec = r
for x in res.diagnosis.dropped:
    for p in x.problems: print(x.sentence.id, p.line()[:400])
print([s.text for s in res.diagnosis.kept.sentences][:1])
r = go2("tickonly", "Xx")
res, md, js, rec = r
for x in res.diagnosis.dropped:
    for p in x.problems: print(x.sentence.id, p.line()[:400])
