from harness import *
import io, csv
base_b = (CASE/"breakdown.csv").read_bytes()
base_c = (CASE/"changelog.csv").read_bytes()
base_h = (CASE/"header.md").read_bytes()
base_br = (CASE/"brief.md").read_bytes()
cases = {
 "bom": ("breakdown.csv", lambda r: b"\xef\xbb\xbf"+r),
 "bom_twice": ("breakdown.csv", lambda r: b"\xef\xbb\xbf\xef\xbb\xbf"+r),
 "nul": ("breakdown.csv", lambda r: r.replace(b"iOS", b"i\x00OS", 1)),
 "utf16": ("breakdown.csv", lambda r: r.decode().encode("utf-16")),
 "latin1": ("breakdown.csv", lambda r: r.replace(b"ROW", "RÖW".encode("latin-1"))),
 "cr_only": ("breakdown.csv", lambda r: r.replace(b"\n", b"\r")),
 "crlf": ("breakdown.csv", lambda r: r.replace(b"\n", b"\r\n")),
 "huge_cell": ("breakdown.csv", lambda r: r.replace(b"iOS", b"x"*131073, 1)),
 "big_cell_ok": ("breakdown.csv", lambda r: r.replace(b"iOS", b"x"*100000, 1)),
 "formula_val": ("breakdown.csv", lambda r: r.replace(b"2292", b'=1+1', 1)),
 "formula_seg": ("breakdown.csv", lambda r: r.replace(b"iOS", b'=cmd|" /C calc"!A0')),
 "quote_open": ("breakdown.csv", lambda r: r+b'2026-11-29,"iOS,US,5\n'),
 "tab_cell": ("breakdown.csv", lambda r: r.replace(b"iOS", b"i\tOS")),
 "empty_lines": ("breakdown.csv", lambda r: b"\n\n"+r+b"\n\n\n"),
 "header_only": ("breakdown.csv", lambda r: r.split(b"\n")[0]+b"\n"),
 "dup_cols": ("breakdown.csv", lambda r: r.replace(b"platform,country", b"platform,platform", 1)),
 "ctrl_header": ("breakdown.csv", lambda r: r.replace(b"platform", b"plat\x07form", 1)),
 "deep_docx": None,
 "cl_formula": ("changelog.csv", lambda r: r+b'2026-11-20,,release,all,,"=HYPERLINK(""http://x"")"\n'),
 "cl_bar": ("changelog.csv", lambda r: r+b'2026-11-20,,release,all,,a | b\n'),
 "cl_nl": ("changelog.csv", lambda r: r+b'2026-11-20,,release,all,,"Name: line1\n## inj"\n'),
 "cl_31": ("changelog.csv", lambda r: r+b"".join(f"2026-11-{(i%28)+1:02d},,release,all,,E{i}: x\n".encode() for i in range(31))),
 "hdr_utf16": ("header.md", lambda r: r.decode().encode("utf-16")),
 "hdr_nul": ("header.md", lambda r: r.replace(b"Daily", b"Da\x00ily")),
 "brief_binary": ("brief.md", lambda r: bytes(range(256))*10),
 "brief_empty_ws": ("brief.md", lambda r: b"   \n\n  \n"),
 "brief_big_line": ("brief.md", lambda r: b"x"*5_000_000),
}
for name, spec in cases.items():
    if spec is None: continue
    fname, fn = spec
    d = case_copy("in_"+name, edits={fname: fn})
    try:
        s, e, md, js, o = run(d)
    except Exception as ex:
        print(f"{name:14} EXC {type(ex).__name__}: {str(ex)[:150]}"); continue
    last = e[-1] if e else ""
    last = last.replace(str(d), "<d>")
    print(f"{name:14} status {s} len(err)={len(last)} {last[:210]}")
