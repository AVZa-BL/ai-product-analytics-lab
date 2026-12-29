import random, sys
from harness import *
from analyst_iv_diagnose.tables import escape_prose, code_span
from markdown_it import MarkdownIt
md = MarkdownIt("gfm-like", {"linkify": False, "html": True})
TOK = ["#","##","-","+","*","**","_","__","`","``","```","~~~","~~","[","]","(",")","<",">","</","<!--","-->","|","\\","&","&#35;","&lt;","!","!["," ","  ","    ","\t","\n","\r","\u2028","\u2029","\u0085","\x0b","\x0c","\x1c","1.","1)","=","===","---","***","___",":","://","www.","@","$","$$","a","b","http","https","mailto:","[x]:","[^1]","{{","}}","%","^",";","?","'","\"","\u00a0","\u200b","\u202e","\ufeff","\u3000","\u2003","\U000e0041","\ud800","<a href=x>","<img src=x>","<script>","javascript:","x=y","E1","S2",".",",","0","9"]
def render_inline_item(s):
    return f"- S1 (describes, all): {s}\n  - E2 [parsed] {s}\n"
def render_table_cell(s):
    return f"| h1 | h2 |\n| --- | --- |\n| {s} | x |\n"
def render_line(s):
    return f"{s}\n"
def bad(text):
    out=[]
    def walk(ts):
        for t in ts:
            if t.type in ("html_block","html_inline","link_open","image","fence","code_block","code_inline","em_open","strong_open","s_open","hr","blockquote_open","heading_open","footnote_ref","footnote_block_open"):
                out.append(t.type)
            if t.type in ("table_open",) : out.append("table")
            if t.children: walk(t.children)
    walk(md.parse(text)); return out
random.seed(7)
fails = {}
N = int(sys.argv[1]) if len(sys.argv)>1 else 20000
for i in range(N):
    s = "".join(random.choice(TOK) for _ in range(random.randint(1,12)))
    e = escape_prose(s)
    for ctx, fn, expect in (("item", render_inline_item, set()), ("cell", render_table_cell, {"table"}), ("line", render_line, set())):
        got = set(bad(fn(e)))
        extra = got - expect
        if ctx=="line" and e == "":
            continue
        if extra:
            key=(ctx, tuple(sorted(extra)))
            fails.setdefault(key, []).append(s)
print("samples", N)
for k,v in fails.items():
    print(k, len(v), [repr(x) for x in v[:3]])
