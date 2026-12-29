import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/"
src = S + "src/analyst_iv_diagnose/verify_claims.py"
cut(src, '''def _empty(*rules: str) -> WordClass:
    return WordClass(rules=rules, forms=())


''')
cut(src, '''# The 17 classes, in the order of the contract. A class with no forms yet is filled where its
# rule is written. The Causal row and the closed world are tables of lemmas, here one line for each,
# every form written out; the others are written as the contract lists them.
''', '''# The 17 classes, in the order of the contract. The Causal row and the closed world are tables of
# lemmas, here one line for each, every form written out; the others are written as the contract
# lists them.
''')
cut(src, "_LEMMA_OF, _empty, _UNUSUAL,", "_LEMMA_OF, _UNUSUAL,")
