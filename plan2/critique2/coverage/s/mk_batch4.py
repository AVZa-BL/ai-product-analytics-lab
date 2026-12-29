import json
M=[]
def add(name,file,old,new,what,count=1): M.append(dict(name=name,file=file,old=old,new=new,what=what,count=count,tests=None))
add("N1_notice","tables.py","a paraphrase of a causal recommendation can pass. ","a paraphrase of a causal recommendation may pass. ","10 free-text notice text")
add("N2_onset_sentence","tables.py",'ONSET_SENTENCE: Final[str] = "An onset is a timing aid, never a test."','ONSET_SENTENCE: Final[str] = "An onset is a timing aid, not a test."',"4.3 printed sentence")
add("N3_discharged","tables.py","discharged by a recommendation (`gate.rival`), not by a reading: ","discharged by a recommendation (`gate.rival`), not by reading: ","9.4 line 7 of the final report")
add("N4_state_relations","gates.py",'STATE_RELATIONS: Final = "closed: relations are computed for additive headlines"','STATE_RELATIONS: Final = "closed: relations are computed for an additive headline"',"3.4 gate.state of a ratio headline")
add("N5_state_daypair","gates.py",'STATE_DAY_PAIR: Final = "closed: no onset on a day pair"','STATE_DAY_PAIR: Final = "closed: no onset on a day-pair"',"4.3 gate.state of a day pair")
add("N6_no_campaign","gates.py",'"closed: the campaign has no product test (9.1)"','"closed: the campaign has no product test (9.2)"',"D16 campaigns gate.state")
add("N7_reversal_text","gates.py","read the splits as marginal\"","read the splits as marginal.\"","10 reversal line")
add("N8_gate_state_form","gates.py",'return f"closed at condition {number}: {reason}"','return f"closed at condition {number} of 7: {reason}"',"9.4 gate.state form")
add("N9_limit_in_text","verify_claims.py","cannot be judged: history too short","cannot be judged: history is too short","D2/D8 registered phrase (docstring only)",count=1)
json.dump(M,open("batch4.json","w"),indent=1); print(len(M))
