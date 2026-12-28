import sys, json, subprocess; sys.dont_write_bytecode=True
from analyst_iv_diagnose.tables import escape_prose
def ast(md, fmt):
    p = subprocess.run(["pandoc","-f",fmt,"-t","json"], input=md, capture_output=True, text=True)
    def walk(n, acc):
        if isinstance(n, dict):
            if "t" in n: acc.append(n["t"])
            for v in n.values(): walk(v, acc)
        elif isinstance(n, list):
            for v in n: walk(v, acc)
        return acc
    tags = walk(json.loads(p.stdout)["blocks"], [])
    return {t: tags.count(t) for t in ("Link","Math","Image","RawInline","Header","BulletList")  if tags.count(t)}
samples = {
 "bare url": "see http://evil.example/x?a=1 now",
 "www": "see www.evil.example now",
 "email": "mail a@b.example now",
 "math": "cost $$x$$ and $y$",
 "md-link (control)": "[click](http://evil.example)",
 "angle autolink (control)": "<http://evil.example>",
}
for k, t in samples.items():
    e = escape_prose(t)
    print(f"{k:26} escaped==input: {e==t!s:5} gfm: {ast(e,'gfm')} | commonmark: {ast(e,'commonmark')} | raw-input gfm: {ast(t,'gfm')}")
