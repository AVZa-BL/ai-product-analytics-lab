import json, sys
R = json.load(open("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/oracle-reuse/data/examples.A.json"))
a, b = int(sys.argv[1]), int(sys.argv[2])
for r in R:
    if a <= r["cell"] <= b:
        f = [r["section"], r["kind"], r["metric"], r["windows"], r["segment"], r["event"], r["age"], f'{r["cause_kind"]}/{r["predicts"]}/{r["check"]}', r["action"], r["fixture"], f'exp={r["expect"]}' if r["expect"] else "", f'oth={r["others"]}' if r["others"] else "", f'prior={r["prior"]}' if r["prior"] else "", f'rep={r["repeat_of"]}' if r["repeat_of"] else ""]
        print(f'#{r["cell"]} L{r["line"]} {r["row"]} {"P" if r["ok"] else "F"} [{r["why"]}]')
        print("   ", " | ".join(x for x in f if x))
        print("    T:", r["text"] if len(r["text"]) < 700 else r["text"][:200] + "...")
        print("    C:", r["cites"])
