import json, sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8').read()
i = t.index('{')
obj, end = json.JSONDecoder().raw_decode(t[i:])
print('top keys', list(obj.keys()), 'trailing', len(t) - i - end)
inner = obj.get('result', obj)
if isinstance(inner, str):
    inner = json.loads(inner)
print('inner type', type(inner).__name__, (list(inner.keys()) if isinstance(inner, dict) else len(inner)))
json.dump(inner, open(dst, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
