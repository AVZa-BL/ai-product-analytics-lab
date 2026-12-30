"""F8: T30's quote of verify_claims.py without the lifecycle block (the fenced body is copied from the generated
file, never retyped), and the prose of T32 (section and template alike) that says where the lifecycle words are
written. Run with python3 -I."""
import re
import sys
from pathlib import Path

P2 = Path(sys.argv[1])
BODY = Path(sys.argv[2]).read_text(encoding="utf-8")
assert BODY.endswith("\n") and not BODY.endswith("\n\n")

REL = "analyst-iv-diagnose/src/analyst_iv_diagnose/verify_claims.py"
pattern = re.compile(r"(<!-- file: " + re.escape(REL) + r" -->\n(`{3,}))python\n(.*?)\n\2\n", re.S)

t30 = P2 / "sections" / "T30.md"
text = t30.read_text(encoding="utf-8")
assert len(pattern.findall(text)) == 1
text = pattern.sub(lambda m: m.group(1) + "python\n" + BODY[:-1] + "\n" + m.group(2) + "\n", text, count=1)
t30.write_text(text, encoding="utf-8")
print("patched T30.md block")

EDITS = [
    (
        "no retention word is refused yet (the first of the 15 forms is quoted; the others fail alike):",
        "no retention word can be refused yet: the class `retention_lifecycle` has been registered with no forms "
        "until this task, and the ledger holds no lifecycle entry that the sentence of a form could cite, so the "
        "harness cannot even type it (the first of the 15 forms is quoted; the others fail alike):",
    ),
    (
        "fail because no lifecycle entry exists, the tie-out is not checkable on every file, the flag is unknown, "
        "the count of checks that cannot be run still reads four and no word of the list is refused, and none "
        "fails for a missing file or a name that does not import.",
        "fail because no lifecycle entry exists (the 15 forms cannot cite one, and the class of their words has no "
        "form until this task writes them), the tie-out is not checkable on every file, the flag is unknown and "
        "the count of checks that cannot be run still reads four, and none fails for a missing file or a name "
        "that does not import.",
    ),
    (
        "and `verify_claims` refuses the 15 retention words, and `churn` without the late-arriving data check, "
        "in a sentence that cites a lifecycle entry.",
        "and `verify_claims` gets the rule D19, which this task writes: the 15 retention words fill the class "
        "`retention_lifecycle` (registered with no forms until now), the faults `lifecycle` and `churn` say how "
        "they are refused, and `_lifecycle` refuses the 15 words in a sentence that cites a lifecycle entry, "
        "and `churn` and `churned` there unless the sentence also cites the late-arriving data check.",
    ),
]
for name in ("T32.md", "T32.tpl.md"):
    path = P2 / "sections" / name
    text = path.read_text(encoding="utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (name, text.count(old), old[:60])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    print("patched", name)
