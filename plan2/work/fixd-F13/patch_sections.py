"""F13: bring the fenced bodies of the sections up to date (python3 -I). Copies the sandbox file's text; never retypes."""
import pathlib, re, sys
P = pathlib.Path(sys.argv[1])           # plan2
SB = P / "sandbox2/analyst-iv-diagnose"
OLD_BACKUP = P / "work/patches/fixd-F13"  # the sandbox files before the fix
PKG = "analyst-iv-diagnose/"

def blocks(text, rel):
    """(start, end) line indexes of the body of each fenced block that follows the marker of rel."""
    lines = text.split("\n")
    out = []
    for i, line in enumerate(lines):
        if line == f"<!-- file: {PKG}{rel} -->":
            m = re.match(r"^(`{3,})", lines[i + 1])
            assert m, (rel, i)
            fence = m.group(1)
            j = i + 2
            while lines[j] != fence:
                j += 1
            out.append((i + 2, j))
    return lines, out

def body_of(lines, span):
    return "\n".join(lines[span[0]:span[1]]) + "\n"

def set_body(lines, span, new_text):
    assert new_text.endswith("\n") and not new_text.endswith("\n\n")
    lines[span[0]:span[1]] = new_text[:-1].split("\n")

def patch(section, rel, fn, which=0):
    path = P / f"sections/{section}.md"
    text = path.read_text()
    lines, spans = blocks(text, rel)
    assert len(spans) > which, (section, rel, len(spans))
    new = fn(body_of(lines, spans[which]))
    set_body(lines, spans[which], new)
    out = "\n".join(lines)
    assert out != text
    path.write_text(out)
    print("patched", section, rel)

OLD = '''    "- a change beyond all 12 earlier changes: 38.7% and 62.1%, more with more earlier changes"
    " (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has {n}"
'''
NEW = '''    "- a change beyond all 12 earlier changes: 38.7% and 62.1% (not located 0.00% and 0.16%,"
    " onset_days above 7 in 0.01% and 6.69%), more with more earlier changes"
    " (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has {n}"
'''
def constant_only(body):
    assert body.count(OLD) == 1
    return body.replace(OLD, NEW)

def copy_of(relpath, before_name):
    def fn(body):
        assert body == (OLD_BACKUP / before_name).read_text(), "the quoted block is not the sandbox file as it was"
        return (SB / relpath).read_text()
    return fn

# eras of tables.py between the test that pins the clause (T27) and the last quote: the constant only
for t in ("T27", "T28", "T29", "T32"):
    patch(t, "src/analyst_iv_diagnose/tables.py", constant_only)
# last quotes: the sandbox files whole
patch("T27", "tests/test_rank.py", copy_of("tests/test_rank.py", "test_rank.py"))
patch("T34", "src/analyst_iv_diagnose/tables.py", copy_of("src/analyst_iv_diagnose/tables.py", "tables.py"))
patch("T34", "src/analyst_iv_diagnose/report.py", copy_of("src/analyst_iv_diagnose/report.py", "report.py"))
