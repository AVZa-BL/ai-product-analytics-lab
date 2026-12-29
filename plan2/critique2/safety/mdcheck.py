"""Render markdown with markdown-it and list structural anomalies."""
import re, sys
from markdown_it import MarkdownIt
md = MarkdownIt("gfm-like", {"linkify": False, "html": True})
KNOWN = None
def anomalies(text, allowed_headings=None):
    toks = md.parse(text)
    out = []
    def walk(ts, depth=0):
        for t in ts:
            if t.type in ("html_block","html_inline"): out.append((t.type, t.content[:100]))
            if t.type in ("link_open",): out.append(("link", t.attrs))
            if t.type in ("image",): out.append(("image", t.attrs))
            if t.type in ("fence","code_block"): out.append((t.type, t.content[:100]))
            if t.type=="heading_open": out.append(("heading", t.tag))
            if t.type=="hr": out.append(("hr",""))
            if t.type in ("blockquote_open",): out.append(("blockquote",""))
            if t.children: walk(t.children, depth+1)
    walk(toks)
    return out
if __name__=="__main__":
    t = open(sys.argv[1], encoding="utf-8").read()
    for a in anomalies(t): print(a)
