import os, re, subprocess
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2/analyst-iv-diagnose"
W = P / "work/fixc-G4"
md = P / "sections/T34.md"
tpl = P / "sections/T34.tpl.md"
red = P / "sections/T34.red.txt"


def fence(body, lang=""):
    longest = max([len(m) for m in re.findall(r"`+", body)] + [2])
    f = "`" * (longest + 1)
    return f"{f}{lang}\n{body.rstrip(chr(10))}\n{f}"


def replace_block(text, rel, new_body, lang):
    head = f"<!-- file: analyst-iv-diagnose/{rel} -->\n"
    assert text.count(head) == 1
    start = text.index(head) + len(head)
    m = re.match(r"(`{3,})[a-z]*\n", text[start:])
    f = m.group(1)
    end = text.index("\n" + f + "\n", start + m.end()) + len(f) + 2
    return text[:start] + fence(new_body, lang) + "\n" + text[end:]


def once(text, old, new):
    assert text.count(old) == 1, (text.count(old), old[:80])
    return text.replace(old, new)


# 1. the saved failing run: raw output, nothing to normalise
red.write_text((W / "red34_pre.raw.txt").read_text())

# 2. prose
looks_row_start = "| `test_the_retention_range_and_the_looks_count_the_series_the_intervals_and_the_contrasts` (2 rows) |"
new_row = (
    "| `test_an_interval_or_a_contrast_is_exceeded_when_the_figures_it_prints_leave_out_zero` (5 rows) | The looks of the six-week table with the ends of every interval and contrast set by hand: an interval around zero is not exceeded, a low or a high that prints as 0.000000 (2.48e-8 from zero) is not, and one that prints as 0.000001 or -0.000001 (5e-7) is, so that k is the 3 series alone or 8 with the 3 intervals and the 2 contrasts. | A look counted on the exact float of an interval that its entries print as 0.000000, which the table shows and the gate reads as not excluding zero, so that the looks line says `exceeded` beside a figure that does not, or a boundary that is not the sixth decimal. |\n"
)
edits = [
    ("`tests/test_retention_pipeline.py` holds 24 tests of 41 rows", "`tests/test_retention_pipeline.py` holds 25 tests of 46 rows"),
    (
        "and `cli.py`.\n\n@@FILE" if False else "the tables, the two sections and the flag are in `tables.py`, `report.py` and `cli.py`.",
        "the tables, the two sections and the flag are in `tables.py`, `report.py` and `cli.py`. An interval or a contrast is counted as exceeded by the figures that its entries print, six decimals rounded half up like every entry, and not by the float they come from: a low of 0.0000000248 is printed 0.000000, which the table shows and the gate reads as not excluding zero, so it is not counted.",
    ),
    (
        "to the looks (a range that cannot be judged, the intervals of the older window, the side of a contrast)",
        "to the looks (a range that cannot be judged, the intervals of the older window, the side of a contrast, the sixth decimal that is printed and the end of an interval that is read)",
    ),
    (
        "- The changes of Step 5 are hand-made and not exhaustive.",
        "- An interval or a contrast is counted as exceeded when the figure that its entry prints (six decimals, half up) is above or below zero; the contract's words say only that it excludes 0.\n- The changes of Step 5 are hand-made and not exhaustive.",
    ),
]
for path in (md, tpl):
    text = path.read_text()
    for old, new in edits:
        text = once(text, old, new)
    text = once(text, looks_row_start, "@@ROW@@")
    # the new row goes after the looks row: find the line, append
    lines = text.split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith("@@ROW@@"))
    lines[i] = looks_row_start + lines[i][len("@@ROW@@"):]
    lines.insert(i + 1, new_row.rstrip("\n"))
    path.write_text("\n".join(lines))

# 3. blocks
text = md.read_text()
for rel, lang in (("src/analyst_iv_diagnose/computed_table.py", "python"), ("tests/test_retention_pipeline.py", "python")):
    text = replace_block(text, rel, (SB / rel).read_text(), lang)

# 4. the red block as the template includes it (the whole file)
tmp = W / "red_include34.tpl.md"
tmp.write_text(f"@@INCLUDE {red}@@\n")
env = dict(os.environ, PLAN_PROJECT="analyst-iv-diagnose", PLAN_SANDBOX=str(P / "sandbox2"), PLAN_BASELINE=str(P / "baseline3"),
           PLAN_CONTRACT=str(P / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"), PLAN_WORK=str(P / "work"))
out = subprocess.run(["python3", str(P / "tools/embed.py"), str(tmp)], env=env, capture_output=True, text=True, check=True).stdout.rstrip("\n")
old_block = re.search(r"```text\n[F.]+ +\[100%\]\n=+ short test summary info =+\n.*?43 failed, 5 passed, 130 deselected in 0\.XXs\n```", text, re.S)
assert old_block
text = text[: old_block.start()] + out + text[old_block.end():]

# 5. Step 5
text = once(text, "The writers made **46 hand-made changes**", "The writers made **53 hand-made changes**")
text = once(text, "41 were refused by at least one test and 5 were refused by no test", "48 were refused by at least one test and 5 were refused by no test")
md.write_text(text)
print("done")
