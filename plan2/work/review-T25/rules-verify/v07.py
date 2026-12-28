from vlib import *
from analyst_iv_diagnose.premise import UP_WORDS, DOWN_WORDS
print(sorted(UP_WORDS)); print(sorted(DOWN_WORDS))
contract_up = "rose rise rises risen grew gained increased higher up above".split()
contract_down = "fell fall falls fallen dropped decreased declined lost lower down below".split()
print("up equal:", set(UP_WORDS)==set(contract_up), "down equal:", set(DOWN_WORDS)==set(contract_down))
from analyst_iv_diagnose.verify_claims import WORD_CLASSES
sh = WORD_CLASSES["share_coincidence"].forms
print(sh)
print(WORD_CLASSES["premise_agreement"].forms)
