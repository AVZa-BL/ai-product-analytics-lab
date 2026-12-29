import sys, json, re, copy
sys.path.insert(0, '.')
from lib import *
from t04_variants import variant
rows = json.load(open('copy/tests/data/rules/retention_words.json'))
bind = json.load(open('copy/tests/data/rules/binding.json'))
PICK = [2,3,4,5,6,7,8,15,16,17,21,22,24,27,28,29,30,31,32,43,47,48,51]
PLURAL = {"country":"countries","device_type":"device_types","region":"regions","platform":"platforms"}
def tx(row, col, v1, v2):
    r = copy.deepcopy(row)
    def f(s):
        if not isinstance(s,str): return s
        s = s.replace('platform=iOS', f'{col}={v1}').replace('platform=Android', f'{col}={v2}')
        s = s.replace('dim="platform"', f'dim="{col}"')
        s = s.replace('platforms', PLURAL[col]).replace('platform', col)
        s = s.replace('iOS', v1).replace('Android', v2)
        return s
    for k in ('text','segment'): r[k]=f(r[k])
    r['cites']=[f(c) for c in r['cites']]
    return r
def main():
    base = fixture("case")
    res = {}
    def verdict(fx, row):
        try:
            ps = run_row(fx, row)
            return sorted({p.code for p in ps}), [p.message[:110] for p in ps]
        except Exception as e:
            return ["ERR"], [f"{type(e).__name__}: {str(e)[:150]}"]
    for col, v1, v2, name in [("country","US","ROW","country"), ("device_type","phone","tablet","device"), ("region","North America","Rest of world","region")]:
        fx = fx_from_files(variant(col, v1, v2, name))
        for i in PICK:
            row = rows[i]
            a, am = verdict(base, row)
            b, bm = verdict(fx, tx(row, col, v1, v2))
            flag = "" if a == b else "  <<< DIFF"
            print(f"{name:8} row{i:<3} {row['id']:<14} {'P' if row['ok'] else 'F'} orig={a} var={b}{flag}")
            if a != b:
                print("      orig:", am[:2]); print("      var :", bm[:3]); print("      text:", tx(row, col, v1, v2)['text'][:200])

if __name__ == '__main__':
    main()
