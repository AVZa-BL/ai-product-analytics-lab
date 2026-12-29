import sys; sys.path.insert(0,'.')
exec(open('t11_retention.py').read().split("def go(")[0])
row = dict(H)["H5 cohort sizes"]
for p in run_row(fx, row): print(p.code, '|', p.message)
r2 = sent("At D1 the cohorts held 6,438 installs in the base week and 4,411 in the current week.", ["retention.cohort_size_base","retention.cohort_size_current",DEF])
print("with D1 written:", [p.message[:100] for p in run_row(fx, r2)])
# same, citing no definition entry: a sentence about cohorts that cites no age-bearing... 
r3 = sent("The cohorts held 6,438 installs in the base week and 4,411 in the current week.", ["retention.cohort_size_base","retention.cohort_size_current"])
print("no definition cited:", [p.message[:140] for p in run_row(fx, r3)])
