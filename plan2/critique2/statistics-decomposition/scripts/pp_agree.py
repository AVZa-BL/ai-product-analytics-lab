from analyst_iv_diagnose.figures import scan, entry_figures, agrees
src=entry_figures("-0.020846",-0.020846,"pp")
print("source figures",src)
for s in ["The change is -2.08 pp.","The change is -0.020846 pp.","The change is -0.02 pp.","The change is -0.020846.","The change is -2.0846 pp.","The change is -2.08 percent.","The change is -2.08%.","The change is -2.1 pp","The change is 2.08 pp"]:
    figs=scan(s)
    print(repr(s),[ (f.text,f.value,f.unit,f.decimals) for f in figs],[agrees(f,src[0]) for f in figs])
