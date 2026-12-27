"""Split the rule tables of contract section 8 (8.1 to 8.6) into rows and cells (stdlib only)."""
import re, json, sys
C = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
lines = open(C, encoding="utf-8").read().split("\n")

def split_row(s):
    # split on '|' not inside backticks
    out, cur, inb = [], "", False
    for ch in s:
        if ch == "`": inb = not inb
        if ch == "|" and not inb:
            out.append(cur); cur = ""
        else:
            cur += ch
    out.append(cur)
    return [c.strip() for c in out[1:-1]]

def tables():
    sec = None; res = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r"^### (8\.\d) ", ln)
        if m: sec = m.group(1)
        if ln.startswith("## ") and not ln.startswith("## 8"): sec = None if sec and not ln.startswith("###") else sec
        if sec and ln.startswith("| ") and i + 1 < len(lines) and lines[i+1].startswith("| ---"):
            hdr = split_row(ln); j = i + 2; rows = []
            while j < len(lines) and lines[j].startswith("|"):
                rows.append((j + 1, split_row(lines[j]))); j += 1
            res.append((sec, hdr, rows)); i = j; continue
        i += 1
    return res

if __name__ == "__main__":
    n_rows = n_cells = n_ex = 0
    for sec, hdr, rows in tables():
        print(sec, hdr, len(rows))
        for ln, cells in rows:
            if len(cells) != len(hdr): print("  BAD COLS", ln, len(cells))
