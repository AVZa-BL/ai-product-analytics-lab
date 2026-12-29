import sys, pathlib
plan = pathlib.Path(sys.argv[1]); mode = sys.argv[2]   # check | write
sb = plan / "sandbox2" / "analyst-iv-diagnose"
md = plan / "sections" / "T34.md"
s = md.read_text(encoding="utf-8")
orig = {"src/analyst_iv_diagnose/diagnose.py": plan / "work/fixc-G5/diagnose.py.orig",
        "tests/test_retention_pipeline.py": plan / "work/fixc-G5/test_retention_pipeline.py.orig"}
for rel in orig:
    marker = f"<!-- file: analyst-iv-diagnose/{rel} -->\n```python\n"
    assert s.count(marker) == 1, (rel, s.count(marker))
    start = s.index(marker) + len(marker)
    end = s.index("\n```\n", start) + 1     # the body ends with its own newline
    body = s[start:end]
    before = orig[rel].read_text(encoding="utf-8")
    new = (sb / rel).read_text(encoding="utf-8")
    assert new.endswith("\n") and not new.endswith("\n\n"), rel
    print(rel, "block equals original file:", body == before, "| equals sandbox now:", body == new)
    if mode == "write":
        assert body == before
        s = s[:start] + new + s[end:]
if mode == "write":
    md.write_text(s, encoding="utf-8")
    print("written")
