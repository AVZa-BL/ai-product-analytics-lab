import json
M=[]
def add(name,file,old,new,what,count=1): M.append(dict(name=name,file=file,old=old,new=new,what=what,count=count,tests=None))
add("C1_cell_not_yet","cohorts.py","    if last_day > last_complete:","    if last_day >= last_complete:","4.6 not_yet_observable boundary")
add("C2_cell_provisional","cohorts.py","    if last_day + timedelta(days=lag_days) > last_complete:","    if last_day + timedelta(days=lag_days) >= last_complete:","4.6 provisional boundary")
add("C3_bonferroni","cohorts.py","_BONFERRONI: Final = 0.05","_BONFERRONI: Final = 0.1","4.6 Bonferroni 0.05/m")
add("C4_other_share_floor","computed_table.py","abs(change) >= SHARE_FLOOR * abs(net)","abs(change) > SHARE_FLOOR * abs(net)","4.4 share at exactly the floor for the (other) row")
add("C5_new_first_seen","lifecycle.py","if first_seen[player] >= first_day)","if first_seen[player] > first_day)","4.8 new = first_seen on or after the window's first day")
add("C6_resurrected","lifecycle.py","if first_seen[player] < first_day)","if first_seen[player] <= first_day)","4.8 resurrected = first_seen before the first day")
add("C7_ledger_limit","diagnose.py","    if size > LEDGER_CHARACTERS:","    if size >= LEDGER_CHARACTERS:","3.6 400,000 allowed, 400,001 refused")
add("C8_rate_text","tables.py","38.7% and 62.1%","38.6% and 62.1%","4.3 printed headline null rate")
add("C9_rate_text2","tables.py","a series of a change-log scope, in the direction of its change: 26.3% and 37.7%","a series of a change-log scope, in the direction of its change: 26.3% and 37.6%","4.3 printed null rate")
add("W1_culprit","verify_claims.py",'"blame", "blames", "blamed", "blaming", "culprit",','"blame", "blames", "blamed", "blaming",',"8.4 causal list: culprit")
add("W2_gate_p_ref","parameters.py","P_REFERENCE","P_REFERENCE",'noop',count=0)
M=[m for m in M if m["name"]!="W2_gate_p_ref"]
json.dump(M,open("batch3.json","w"),indent=1); print(len(M))
