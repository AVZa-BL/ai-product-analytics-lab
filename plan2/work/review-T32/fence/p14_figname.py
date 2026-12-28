import sys
src = open("p3_pipe.py").read().split('trial("iOS 3.4: new tutorial and SDK update", label="baseline")')[0]
exec(compile(src, "p3", "exec"))
for name in ["7", "100%", "2026-11-23", "-5", "3.4", "18-24", "ev1", "all", "iOS", "E1", "D1 retention"]:
    for style in ("plain", "ticks"):
        txt = (f"{name} precedes the onset of iOS by 4 days." if style == "plain" else f"`{name}` precedes the onset of iOS by 4 days.")
        try:
            trial(f"{name}: new tutorial", sentence_text=txt, label=f"{name!r} {style}")
        except Exception as e:
            print(f"[{name!r} {style}] EXC {type(e).__name__}: {str(e)[:150]}")
