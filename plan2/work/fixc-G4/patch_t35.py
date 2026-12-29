import re, subprocess, sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SB = P / "sandbox2/analyst-iv-diagnose"
W = P / "work/fixc-G4"
md = P / "sections/T35.md"
tpl = P / "sections/T35.tpl.md"
red = P / "sections/T35.red.txt"


def fence(body, lang=""):
    longest = max([len(m) for m in re.findall(r"`+", body)] + [2])
    f = "`" * (longest + 1)
    return f"{f}{lang}\n{body.rstrip(chr(10))}\n{f}"


def replace_block(text, rel, new_body, lang):
    """Replace the fenced body of the block `<!-- file: analyst-iv-diagnose/REL -->`."""
    head = f"<!-- file: analyst-iv-diagnose/{rel} -->\n"
    at = text.index(head)
    assert text.count(head) == 1
    start = at + len(head)
    m = re.match(r"(`{3,})[a-z]*\n", text[start:])
    f = m.group(1)
    end = text.index("\n" + f + "\n", start + m.end()) + len(f) + 2
    return text[:start] + fence(new_body, lang) + "\n" + text[end:]


def once(text, old, new):
    assert text.count(old) == 1, (text.count(old), old[:80])
    return text.replace(old, new)


# 1. the saved failing run
red.write_text((W / "T35.red.txt.new").read_text())

# 2. prose, the same edit in the section and in the template
rows = {
    "after_contrast_words": (
        "| `test_the_contrast_is_worded_with_its_cohort_days_rates_change_and_interval` (1 row) |",
        "| `test_the_points_of_a_fit_are_rounded_half_up_as_the_entries_are_and_a_zero_has_no_sign` (5 rows) | The points in the words of a fit, from the six-decimal text of an entry: a tie is rounded half up (0.012250 is +1.23, and 0.020450 is +2.05, which is what the table prints for the same entry), a negative one away from zero (-1.23), and a figure that rounds to zero, or is zero, is 0.00 with no sign. | Half to even, which prints +2.04 in the words beside a table that reads 0.020450, so that a sentence that copies the words is refused by the figure check, or a -0.00 and a +0.00, which the rule of figures of the contract (3.4) forbids. |\n",
    ),
    "after_segment_of_case": (
        "| `test_for_a_retention_headline_a_segment_is_read_from_its_rate_term_against_the_share_floor` (5 rows) |",
        "| `test_the_total_of_the_case_is_read_from_the_change_of_its_retention_at_the_first_age` (1 row) | The case's total, for a hypothesis that names no segment and no event: the DAU fell and its D1 retention fell (-2.08 pp, 95% interval -3.92 to -0.24 pp, read from the movement of the age, which a total has and a split has not), so the fit is the same sign with its size not read. | A total that is looked for in a split that it has not, and so is never read, or read from a window or an age that is not the headline's. |\n",
    ),
}
edits = [
    ("`tests/test_gate_states_retention.py` holds 18 tests of 54 rows", "`tests/test_gate_states_retention.py` holds 20 tests of 60 rows"),
    (
        "so that `Fit` keeps the keys of the report's JSON. In `gates.py`",
        "so that `Fit` keeps the keys of the report's JSON. The points in the words of a fit are rounded half up and a zero has no sign, as the entries are (0.020450 is `+2.05` in the words, as the table prints it). In `gates.py`",
    ),
    (
        "to the campaign state and to the age that the range and the premise read.",
        "to the campaign state, to the age that the range and the premise read, to the rounding and the sign of the points in the words of a fit and to the entries that the total of the case is read from.",
    ),
    (
        "- The changes of Step 5 are hand-made and not exhaustive.",
        "- The points in the words of a fit are rounded half up, as the entries are; the smallest p of the range in the gate lines (`p_min`, written with `:.4f`) is still rounded half to even, which differs from the entry only for a tie, such as 1/32 with 31 earlier changes (printed 0.0312, entry 0.0313).\n- The changes of Step 5 are hand-made and not exhaustive.",
    ),
]
for path in (md, tpl):
    text = path.read_text()
    for old, new in edits:
        text = once(text, old, new)
    for key, (anchor, new_row) in rows.items():
        text = once(text, anchor, new_row + anchor)
    path.write_text(text)

# template: the lines of the saved run that are quoted
text = tpl.read_text()
text = once(text, "T35.red.txt lines=55-107@@", "T35.red.txt lines=61-119@@")
tpl.write_text(text)

# 3. the section's blocks that are the last quote of their file, copied from the sandbox
text = md.read_text()
for rel, lang in (("src/analyst_iv_diagnose/hypotheses.py", "python"), ("tests/test_gate_states_retention.py", "python")):
    text = replace_block(text, rel, (SB / rel).read_text(), lang)

# 4. the saved failing run as the template includes it (lines 61-119), made by embed's own include
tmp = W / "red_include.tpl.md"
tmp.write_text(f"@@INCLUDE {red} lines=61-119@@\n")
import os
env = dict(os.environ, PLAN_PROJECT="analyst-iv-diagnose", PLAN_SANDBOX=str(P / "sandbox2"), PLAN_BASELINE=str(P / "baseline3"),
           PLAN_CONTRACT=str(P / "base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"), PLAN_WORK=str(P / "work"))
out = subprocess.run(["python3", str(P / "tools/embed.py"), str(tmp)], env=env, capture_output=True, text=True, check=True).stdout.rstrip("\n")
old_block = re.search(r"```text\n={10,} short test summary info =+\n.*?51 failed, 35 passed, 129 deselected in 0\.XXs\n```", text, re.S)
assert old_block, "old red block not found"
text = text[: old_block.start()] + out + text[old_block.end():]

# 5. the Step 5 count
text = once(text, "The writers made **31 hand-made changes**", "The writers made **37 hand-made changes**")
md.write_text(text)
print("done")
