import json, sys
src, outdir = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8').read()
i = t.index('{')
dec = json.JSONDecoder()
obj, end = dec.raw_decode(t[i:])
print('top keys', list(obj.keys()), 'trailing chars', len(t) - i - end)
inner = obj.get('result', obj)
if isinstance(inner, str):
    inner = json.loads(inner)
print('inner keys', list(inner.keys()))
json.dump(inner, open(outdir + '/critique2_result_inner.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('counts', json.dumps(inner.get('counts'), indent=1)[:3000])
print('missing_lenses', inner.get('missing_lenses'))
print('accounting', json.dumps(inner.get('accounting'), indent=1)[:2000])
