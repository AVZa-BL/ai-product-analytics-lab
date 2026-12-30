"""F5: T30's quote of verify_figures.py (the last one), its Step 5 prose, and the counts of both
records that the section prints (T19 and T30)."""
import re

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/"
SB = P + "sandbox2/analyst-iv-diagnose/"

OLD = "and to the two readings of check 2.\n"
NEW = (
    "and to the two readings of check 2. The last 14 changes are to `verify_figures.py` for the review of "
    "the figure scan: `up` and `down` read after a figure (each word, the `to` and the `by` that end the "
    "reading, and the end of the word), the words that the advice for a sign lists and the Markdown that "
    "it names as the cause (each mark, the same mark on both sides, the advice with and without "
    "Markdown); the rows that refuse them are in `tests/test_verify_figures.py`, which T19 writes and this "
    "task runs.\n"
)

for name in ("T30.tpl.md", "T30.md"):
    path = P + "sections/" + name
    text = open(path).read()
    assert text.count(OLD) == 1, name
    text = text.replace(OLD, NEW)
    if name == "T30.md":
        body = open(SB + "src/analyst_iv_diagnose/verify_figures.py").read()
        assert body.endswith("\n") and not body.endswith("\n\n")
        rel = "src/analyst_iv_diagnose/verify_figures.py"
        pattern = re.compile(
            r"(<!-- file: analyst-iv-diagnose/" + re.escape(rel) + r" -->\n(`{3,}))python\n(.*?)\n\2\n", re.S
        )
        assert len(pattern.findall(text)) == 1
        text = pattern.sub(lambda m: m.group(1) + "python\n" + body[:-1] + "\n" + m.group(2) + "\n", text, count=1)
        old = "The writers made **103 hand-made changes**"
        assert text.count(old) == 1
        text = text.replace(old, "The writers made **117 hand-made changes**")
    open(path, "w").write(text)
    print("patched", name)

path = P + "sections/T19.md"
text = open(path).read()
old = "The writers made **109 hand-made changes**"
assert text.count(old) == 1
open(path, "w").write(text.replace(old, "The writers made **120 hand-made changes**"))
print("patched T19.md count")
