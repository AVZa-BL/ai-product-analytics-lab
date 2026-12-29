from harness import *
from mdcheck import anomalies
import collections, re
EVILS = {
 "pipe": 'iOS|x | y',
 "link": '[click](http://evil.example/x)',
 "html": '<img src=x onerror=alert(1)>',
 "script": '<script>alert(1)</script>',
 "heading": '# Heading',
 "quote": 'a"b\\c',
 "backtick": '`code` ``` ~~~',
 "formula": '=HYPERLINK("http://evil","x")',
 "newline": 'iOS\n## Injected heading\n- item',
 "ls": 'iOS\u2028## Injected',
 "bidi": 'iOS\u202e evil',
 "nul_like": 'iOS\x1b[31mred',
 "entity": '&#x23; &lt;b&gt;',
 "email": 'a@b.example www.evil.example https://evil.example',
 "long": 'X'*5000,
 "paren": 'iOS](http://evil) (x',
 "tablebreak": 'iOS |\n| --- |',
 "segcolon": 'a=b;c=d',
 "mathy": '$$x$$',
 "dim_eq": 'platform=iOS',
}
def edit_breakdown(evil):
    def fn(raw):
        t = raw.decode()
        import csv, io
        rows = list(csv.reader(io.StringIO(t)))
        out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
        for r in rows:
            if r[1] == "iOS": r[1] = evil
            w.writerow(r)
        return out.getvalue()
    return fn
for name, evil in EVILS.items():
    d = case_copy("seg_"+name, edits={"breakdown.csv": edit_breakdown(evil)})
    s, e, md, js, o = run(d)
    if md is None:
        print(f"{name:10} status {s} -> {e[-1][:230]}")
        continue
    an = [a for a in anomalies(md) if a[0] != "heading"]
    nh = sum(1 for a in anomalies(md) if a[0]=="heading")
    lines = [l for l in md.split("\n") if re.match(r"^#{1,6} ", l)]
    print(f"{name:10} status {s} headings {nh} lines-with-# {len(lines)} anomalies {an[:3]}")
