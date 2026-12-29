"""My own parse of the contract's section 8 rule tables: one record per item of a Pass or Fail cell."""
import re, json, sys
CONTRACT = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
lines = open(CONTRACT, encoding="utf-8").read().split("\n")

def split_row(line):
    s = line.strip()
    assert s.startswith("|") and s.endswith("|"), line[:60]
    s = s[1:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]

def sections():
    """yield (lineno, header_cells, row_cells) for rows of tables under '## 8.' to '### 8.5' etc."""
    out = []
    in8 = False
    hdr = None
    for i, line in enumerate(lines, 1):
        if line.startswith("## 8."):
            in8 = True
        if line.startswith("## 9.") or line.startswith("### 8.7") or line.startswith("### 8.8"):
            in8 = False
        if line.startswith("### 8.") and not (line.startswith("### 8.7") or line.startswith("### 8.8")):
            in8 = True
        if not in8:
            continue
        if line.startswith("|"):
            cells = split_row(line)
            if set("".join(cells)) <= set("- :"):
                continue
            if cells[0] in ("Id", "Class", "Kind"):
                hdr = cells
                continue
            out.append((i, hdr, cells))
    return out

def items(cell):
    return [x.strip() for x in re.split(r"<br>", cell) if x.strip()]

def records():
    recs = []
    for i, hdr, cells in sections():
        if hdr is None or "Pass" not in hdr:
            continue
        pi, fi = hdr.index("Pass"), hdr.index("Fail")
        rid = cells[0]
        for k, it in enumerate(items(cells[pi])):
            recs.append(dict(line=i, rule=rid, side="pass", k=k+1, item=it))
        for k, it in enumerate(items(cells[fi])):
            recs.append(dict(line=i, rule=rid, side="fail", k=k+1, item=it))
    return recs

if __name__ == "__main__":
    r = records()
    from collections import Counter
    print(len(r), Counter(x["side"] for x in r))
    printed = [x for x in r if re.search(r"[“\"]", x["item"])]
    print("with a quoted text:", len(printed))
    json.dump(r, open("contract_records.json", "w"), indent=1, ensure_ascii=False)
