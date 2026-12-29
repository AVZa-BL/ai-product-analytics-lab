import json, sys
from analyst_iv_diagnose import verify_claims as vc
cf = json.load(open('contract_forms.json'))
m = {'causal':'Causal (D14)','confidence':'Confidence (D14)','quantifier':'Quantifier, size, evaluation (D6)','counterfactual':'Counterfactual (D6)','equivalence':'Equivalence (D6)','noise':'Noise and size of result (D8)','range_phrases':'Range phrases (D8)','time':'Time words (D6)','forecast':'Forecast and persistence (D6)','verdict':'Verdict, proof, refutation, fit (D14, D15)','direction':'Direction (D6)','share_coincidence':'Share and coincidence (D9, D13)','singling_out':'Singling out (D13)','closed_world':'Closed world (D12)','mix_and_rate':'Mix and rate (D10)','retention_lifecycle':'Retention and lifecycle (D19)','premise_agreement':'Premise agreement (D18)'}
def flat(fs): return [x.lower() for x in (fs if not (fs and isinstance(fs[0], list)) else [y for _,b in fs for y in b])]
for k,v in vc.WORD_CLASSES.items():
    code=set(x.lower() for x in v.forms)
    ctr=set(flat(cf[m[k]]))
    print(f"{k:20s} code {len(code):3d} contract {len(ctr):3d}  contract-not-in-code {sorted(ctr-code)}  code-not-in-contract {sorted(code-ctr)}")
