from analyst_iv_diagnose.figures import scan, entry_figures, agrees
src = entry_figures('0.020450', 0.02045, 'pp')
print(src)
for s in ['+2.04 pp','+2.05 pp','2.04 pp','2.05 pp']:
    f = scan(s)
    print(s, f, [agrees(x, y) for x in f for y in src])
