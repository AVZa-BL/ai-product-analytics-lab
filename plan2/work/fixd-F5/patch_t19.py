"""F5: the prose of T19 (section and template alike) and the fenced bodies of its section."""
import re
import sys

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/"
SB = P + "sandbox2/analyst-iv-diagnose/"
FIX = P + "work/fixd-F5/"

PROSE = [
    # Why
    (
        "an unsigned figure after a direction word is read as a magnitude of that direction; `A to B pp`",
        "an unsigned figure beside a direction word is read as a magnitude of that direction (`below`, "
        "`above`, `up` and `down` also read the figure before them: `7.99% down`); `A to B pp`",
    ),
    (
        "is a quantity in words. The risk is high:",
        "is a quantity in words; a fourth edit was made after the review of the plan: a date written "
        "with dots, day first (`30.11.2026`), is a date that D2 holds to the cited entries like an ISO "
        "date, not a version that passes. The risk is high:",
    ),
    # Files
    (
        "keeps every definition of slice 1's `figures.py` as written there but four, adapts four "
        "(`_EXEMPT`, `_PARTS`, `_SPELLED` and the docstring of `spelled_quantities`) and adds one "
        "(`_COUNTED`);",
        "keeps every definition of slice 1's `figures.py` as written there but five, adapts five "
        "(`_EXEMPT`, `_PARTS`, `_SPELLED`, `scan_dates` and the docstring of `spelled_quantities`) and "
        "adds two (`_COUNTED` and `_DOTTED`);",
    ),
    ("and adds nineteen (see the first lines of the file in Step 3)", "and adds twenty-two (see the first lines of the file in Step 3)"),
    ("and 28 rows are new (470 in all)", "and 35 rows are new (477 in all)"),
    ("and 88 rows are new (186 in all)", "and 99 rows are new (197 in all)"),
    # Step 1
    (
        "The two files hold 35 tests and 656 rows (a row is one case of a parametrized test, and a test "
        "with no parameters is one row): 17 tests of 470 rows for the number matcher and 18 tests of 186 "
        "rows for Check 2.",
        "The two files hold 36 tests and 674 rows (a row is one case of a parametrized test, and a test "
        "with no parameters is one row): 18 tests of 477 rows for the number matcher and 18 tests of 197 "
        "rows for Check 2.",
    ),
    (
        "The 15 rows of `figures.json` are the contract's own sentences: ",
        "The first 15 of the 22 rows of `figures.json` are the contract's own sentences: ",
    ),
    (
        "and the battery row S7. Nothing here needs the network, a key or a model.",
        "and the battery row S7; the other 7 were added after the review of the plan: a figure with "
        "`down` or `up` after it (three Fails over an entry of the other sign and one Pass of a fall "
        "written `7.99% down`), `fell from 5,688.7 down to 5,234.4` (Pass), and a date written with dots "
        "that a cited window holds (Pass) and one that no cited entry holds (Fail). Nothing here needs "
        "the network, a key or a model.",
    ),
    (
        "`test_D2_an_unsigned_figure_after_a_direction_word_is_a_magnitude_of_that_direction` (31 rows) | "
        "`fell`, `dropped`, `lost`, `down` and `fell by` over -7.99, and `rose`, `gained`, `up` and "
        "`rose by` over 2.08, pass; the opposite word is refused with `direction`, naming the word, the "
        "figure and the sign of the entry; `below` and `above` read the figure before them, and before a "
        "figure they are also a hedge; a hedge after `by` is the figure's; a signed figure is compared as "
        "written; a word that only ends in a direction word (`markdown`) is none. | `rose 7.99%` passing "
        "for a fall, or a plain figure refused because a word stands before it. |",
        "`test_D2_an_unsigned_figure_after_a_direction_word_is_a_magnitude_of_that_direction` (42 rows) | "
        "`fell`, `dropped`, `lost`, `down` and `fell by` over -7.99, and `rose`, `gained`, `up` and "
        "`rose by` over 2.08, pass; the opposite word is refused with `direction`, naming the word, the "
        "figure and the sign of the entry; `below`, `above`, `up` and `down` read the figure before them "
        "(`7.99% down`) and the opposite word is refused there too, but a `down` or an `up` that `to` or "
        "`by` follows belongs to the next figure (`fell from 5,688.7 down to 5,234.4`, `5,234.4 down by "
        "7.99%`), and `below` and `above` before a figure are also a hedge; a hedge after `by` is the "
        "figure's; a signed figure is compared as written; a word that only ends or starts with a "
        "direction word (`markdown`, `downloaded`) is none; a fall written without its sign is told which "
        "of three it is: the sign, a word that D2 does not read (`declined`, told with the words that are "
        "read) or Markdown round the figure (`**7.99%**`, a code span: told to write it as plain text), "
        "and a bold line that does not touch the figure is not the cause. | `rose 7.99%` passing for a "
        "fall, `7.99% down` passing for a rise or refused for a fall, a plain figure refused because a "
        "word stands before it, or a figure in Markdown told to write a minus sign that cannot help. |",
    ),
    # Step 3
    (
        "(contract 8.7); everything else, the reading of a number as it is written",
        "(contract 8.7); a fourth edit, made after the review of the plan, is `scan_dates`: it reads a "
        "date written with dots, day first (`_DOTTED`: `30.11.2026`), as the date it names, so that D2 "
        "holds it to the cited entries like an ISO date, and `scan` still leaves it out of its figures "
        "(a day that does not exist, `31.02.2026`, is only its text, and a dotted chain of another shape "
        "is a version); everything else, the reading of a number as it is written",
    ),
    (
        "reads an unsigned figure after a direction word as a magnitude of that direction and refuses the "
        "word that disagrees with the sign of the entry, and only then judges",
        "reads an unsigned figure beside a direction word (`up`, `down`, `below` and `above` also after "
        "it, but not a `down` or an `up` that `to` or `by` follows) as a magnitude of that direction, "
        "refuses the word that disagrees with the sign of the entry and tells a fall written without its "
        "sign which of three it is (the sign, a word that is not read, Markdown round the figure), and "
        "only then judges",
    ),
    # Step 4
    ("which now hold the 15 of this task beside the 4 of Check 1", "which now hold the 22 of this task beside the 4 of Check 1"),
    # Step 5
    (
        "and the exemptions that stay) and to Check 2:",
        "and the exemptions that stay, and the dates written with dots: the bounds of the day, the month "
        "and the year, the two edges of the chain, the order of the text and the day that does not "
        "exist) and to Check 2:",
    ),
    (
        "a cite repeated, the two readings, and the phrase that opens each message.\n",
        "a cite repeated, the two readings, and the phrase that opens each message. The changes to `up` "
        "and `down` after a figure and to the advice for a sign (the words that are read, the Markdown "
        "round a figure) were made to `verify_figures.py` as T30 leaves it and are counted under T30.\n",
    ),
    (
        "\n### Step 6 — commit\n",
        "\nRows that the review of the plan asked for were left out here as well: the row of the rules for "
        "`01.01.2025`, two sentences with other words in front of `down` (`came out`, a colon) and a "
        "footnote marker `[1]` named as one. Each runs the same pattern as a row that stays, and each of "
        "the 25 changes made to the dotted dates, to the words read after a figure and to the advice for "
        "a sign (11 here, 14 under T30) is refused by a row that stays. Four changes to the branch that "
        "named a footnote marker survived, so the branch was cut: a marker is the figure 1 like any "
        "other number.\n\n### Step 6 — commit\n",
    ),
    # Limits
    (
        "because `below` is read as a bound and as the sign of a change. A segment value",
        "because `below` is read as a bound and as the sign of a change; `up` and `down` after a figure "
        "are read the same way, so `5.1% down from 7.0%` with no comma after the level is a fall of 5.1 "
        "and is refused against a positive level (a comma, or `down to` and `down by`, ends the "
        "reading). D2 reads fewer words than the check of words does: a fall written `declined`, "
        "`decreased` or `a drop of 7.99%` is not read by D2 and is refused for the unsigned figure, with "
        "advice that lists the words that are read. Markdown round a figure (`**7.99%**`, a code span) "
        "stands between the figure and its word: it is refused, with advice that says so, and nothing is "
        "taken off a sentence. A date written with dots and a year of two digits (`01.01.25`) is read as "
        "a version and held to no entry. A segment value",
    ),
]

FILES = [
    ("src/analyst_iv_diagnose/figures.py", "python", SB + "src/analyst_iv_diagnose/figures.py"),
    ("tests/data/rules/figures.json", "json", SB + "tests/data/rules/figures.json"),
    ("tests/test_figures.py", "python", SB + "tests/test_figures.py"),
    ("tests/test_verify_figures.py", "python", SB + "tests/test_verify_figures.py"),
    ("src/analyst_iv_diagnose/verify_figures.py", "python", FIX + "vf_try_early.py"),
]


def table_row(text):
    """The new row of the table, after the row of the held dates."""
    old_key = "| `test_a_date_is_held_by_its_day_and_an_instant_by_its_moment` (20 rows) |"
    lines = text.split("\n")
    at = [i for i, line in enumerate(lines) if line.startswith(old_key)]
    assert len(at) == 1, at
    new = (
        "| `test_a_date_written_with_dots_is_a_date_and_any_other_dotted_chain_is_a_version` (7 rows) | "
        "`scan_dates` reads `23.11.2026` and `1.1.2025` as dates of that day, in the order of the text "
        "with the ISO dates, and `scan` leaves them out of its figures; `31.02.2026` (no such day) is "
        "only its text; a day above 31, a month above 12, a day or a month of 0, a year of two digits, a "
        "chain of four numbers (`10.0.12.2026`, `1.12.2026.1`), a year of five digits and a version "
        "(`3.4.1`, `v1.12.2026`) are no date, and no figure either. | A date written with dots passing "
        "as a version that no entry has to hold (`01.01.2025` against a window of November 2026), a date "
        "out of range or a version read as a date, or a date and an ISO date read out of the order of "
        "the text. |"
    )
    lines.insert(at[0] + 1, new)
    return "\n".join(lines)


def patch_prose(text):
    for old, new in PROSE:
        assert text.count(old) == 1, (text.count(old), old[:90])
        text = text.replace(old, new)
    return table_row(text)


def patch_block(text, rel, lang, source):
    body = open(source).read()
    assert body.endswith("\n") and not body.endswith("\n\n"), source
    pattern = re.compile(
        r"(<!-- file: analyst-iv-diagnose/" + re.escape(rel) + r" -->\n(`{3,}))" + lang + r"\n(.*?)\n\2\n", re.S
    )
    found = pattern.findall(text)
    assert len(found) == 1, (rel, len(found))
    return pattern.sub(lambda m: m.group(1) + lang + "\n" + body[:-1] + "\n" + m.group(2) + "\n", text, count=1)


def sync_with_section(template_text):
    """The template said 471 rows and the old row of the references; the section says what the tree
    holds (an earlier fix changed the section only). Take those three lines from the section."""
    section = open(P + "sections/T19.md").read().split("\n")
    lines = template_text.split("\n")
    for key in (
        "- Derived test files carry no header:",
        "The two files hold ",
        "| `test_a_character_reference_is_written_out_however_many_digits_it_has`",
    ):
        mine = [i for i, line in enumerate(lines) if line.startswith(key)]
        theirs = [line for line in section if line.startswith(key)]
        assert len(mine) == 1 and len(theirs) == 1, key
        lines[mine[0]] = theirs[0]
    return "\n".join(lines)


for name, blocks in (("T19.tpl.md", False), ("T19.md", True)):
    path = P + "sections/" + name
    text = open(path).read()
    if not blocks:
        text = sync_with_section(text)
    text = patch_prose(text)
    if blocks:
        for rel, lang, source in FILES:
            text = patch_block(text, rel, lang, source)
    open(path, "w").write(text)
    print("patched", name)
