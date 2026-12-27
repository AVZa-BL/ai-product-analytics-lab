import re
import sys

BASE = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/"
T = open(BASE + "work/rb/T02/tpl/roundtrip.tpl.md").read()
OLD = open(BASE + "sections/T02.md").read()  # the section as it stands before this edit (for rows kept as they are)
P = "analyst-iv-diagnose/"
SRC = P + "src/analyst_iv_diagnose/"
TST = P + "tests/"


def cut(text, start, end):
    """The text from the start marker up to (not including) the end marker."""
    a = text.index(start)
    b = text.index(end, a)
    return text[a:b]


def row_of(name):
    for line in T.split("\n"):
        if line.startswith(f"| `{name}`"):
            return line
    raise SystemExit("no row " + name)


# ------------------------------------------------------------------ the rows kept from the old table
r_exact = row_of("test_a_file_that_cannot_be_read_exactly_is_refused")
r_exact = r_exact.replace(
    "The other delimiters, tab and pipe, have no row of their own: their words are in a constant that the copy-drift test holds to slice 1's.",
    "The other delimiters, tab and pipe, have no row of their own: their words are entries of the same constant, which the semicolon row reads but does not tell apart from them (Step 5).",
)
assert "copy-drift" not in r_exact
r_many = row_of("test_a_file_with_many_bad_rows_lists_twenty_of_them")
r_normal = row_of("test_a_normal_export_is_kept_whole_whatever_its_wrapping")
r_size = row_of("test_a_table_is_read_to_its_end_whatever_its_size")
r_bad = row_of("test_a_bad_input_refuses_the_whole_run")
r_bad = r_bad.replace(
    "The backslash, `<` and `>` have no row of their own: they are refused by the same constant as the quote, which the copy-drift test holds to slice 1's.",
    "The backslash, `<` and `>` have no row of their own: they are refused by the same constant as the quote, which the quote row reads but does not tell apart from them (Step 5).",
)
assert "copy-drift" not in r_bad
r_rest = [
    row_of(n)
    for n in (
        "test_a_path_that_cannot_be_used_is_refused_before_any_file_is_parsed",
        "test_a_pipe_is_refused_and_not_waited_for",
        "test_a_file_over_its_limit_is_refused_without_being_read",
        "test_the_six_roles_become_records_tables_texts_and_one_ledger",
        "test_only_the_roles_that_are_given_are_in_the_result",
    )
]

new_rows = [
    "| `test_ids_are_stable` | Ids are `E1`, `E2`, ... in the order given, and the same facts give the same ids again; `extended` appends after what is there, keeps its ids and returns a new ledger; `get` and `in` answer for an id; entries given in another order are refused (an id is a position). `is_entry_id` accepts `E1`, `E12` and `E999` and refuses a lower-case letter, a leading zero, zero, a space, trailing text or a line break, a bare `E`, the empty text and a non-ASCII digit. | A replay or a golden file that cites `E4` and means another figure; a ledger whose entries can be reordered; an id check that lets a look-alike pass (`E03`, `e3`, an Arabic-Indic digit), so that a model could cite what is not an entry. |",
    "| `test_fact_validation` (5 rows) | A fact is refused when it is made: a misspelt trust level, a misspelt unit, a unit with no value, a NaN and an infinity. | A typo in a trust level or a unit that would silently open or close a later check of a figure, and a NaN or an infinity in a JSON that is written without them. |",
    "| `test_json_and_render` | Every key of an entry in one order, with `withheld` after `trust`; one prompt line per entry, `E12 [parsed] label: text (file, location)`, with the label and its colon left out when there is none; a label, a cell, a file name or a location that holds any of the ten line breaks that `str.splitlines` knows cannot add a line of its own and stays in its line; `withhold` keeps every entry, its order, label, file, location and trust, destroys the text, the value and the unit, leaves the ledger it was called on as it was and prints `WITHHELD`; an id that is not in the ledger (a typo, a lower-case letter, one known and one not) is refused. | A header or a cell that writes a line of the prompt (`E999 [computed] control converted 99.9%`), so that a figure of the sender's is taken for computed; a figure that is still shown after it was withheld; a withhold of a mistyped id that withholds nothing and says nothing; a key order that changes from one report to the next. |",
    "| `test_a_text_gives_one_fact_per_paragraph_and_nothing_is_parsed` (2 rows) | One fact per paragraph, numbered `paragraph N` from 1 in file order, with no label, the file's name and trust `parsed`: a byte-order mark and blank lines in front, CRLF line ends, three blank lines between two paragraphs, a line of spaces between two others (it ends a paragraph too), and a heading and a list that stay as written in their paragraph; a lone CR as the line end. | A paragraph merged with the next or split in two, a mark left in the first, a heading or a list taken apart so that a quote of the paragraph is no longer a quote of the file, a paragraph number that counts the blank ones, a file with old Mac line ends read as one paragraph. |",
    "| `test_control_and_invisible_characters_are_removed_and_spaces_made_ordinary` | The control characters (escape, bell), a zero-width space, a right-to-left override and tag characters are removed; a no-break space and a narrow no-break space become ordinary spaces; a tab and a line feed are kept. | Text that nobody can see (the tag characters can write it) that reaches the report as a quote, and a phrase or a figure that a no-break space keeps from matching the sender's own. |",
    "| `test_a_text_that_cannot_be_read_exactly_is_refused` (3 rows) | Bytes that are not UTF-8 (with the offset of the first), a NUL, and a text of nothing but blanks and invisible characters are refused whole; the message starts with the file's name, and for a bad byte it gives the offset and the fix. | A bad byte replaced by a mark, a binary file read as text, a brief with nothing in it that goes on to a model. |",
    "| `test_paragraphs_and_table_cells_are_facts_with_their_place_and_pictures_are_counted` | The paragraphs of the body and the cells of a table become facts in file order, each with its place (`paragraph 3`, `table 1, row 1, column 2`; an empty paragraph is no fact but is counted), the file's name, trust `parsed` and no value; two pictures are counted and not read. | A quote that cites the wrong paragraph because the empty ones were not counted, a cell lost or read before the paragraph above it, a picture taken for text or lost without a note. |",
    "| `test_a_file_that_is_not_a_word_brief_is_refused_with_the_fix` (10 rows) | A file with no ZIP signature, a zip that is cut off, a zip with no `word/document.xml`, XML that is broken, XML whose entities expand into one another, a document with no text, a tracked insertion, a tracked deletion, hidden text and hidden text that is switched on with a value: each is refused as an `InputError` whose message says which of these it is. | A traceback in place of a refusal; an entity expansion that fills the memory (the XML of an untrusted file is read by `defusedxml`); a brief whose text depends on how it is viewed (which version of a tracked change? the hidden words quoted for all to read); a Word file with no words in it that goes on. |",
    "| `test_a_vanish_mark_that_is_switched_off_is_not_hidden_text` (3 rows) | A `w:vanish` whose value is `0`, `false` or `off` is no hidden text, and the paragraph is read. | A file saved with its hidden-text mark switched off and refused as hidden: an honest brief sent back. |",
    "| `test_a_text_part_that_unzips_past_the_cap_is_refused_unread` | The text part of a Word file is capped at `MAX_PART` bytes once unzipped (the test lowers the cap to 100 and does not build a part of 20 MB): a part past the cap is refused, with a message that names the cap. | A zip bomb: the door caps the bytes of the zipped file, and a small file can unzip to gigabytes of text. |",
]
rows = new_rows + [r_exact, r_many, r_normal, r_size, r_bad] + r_rest
table = "| Test | Guards | Missed without it |\n| --- | --- | --- |\n" + "\n".join(rows) + "\n"

# ------------------------------------------------------------------ the failing run, quoted from a real run
real = open(BASE + "work/rb/T02/failing.out").read()
real = real.replace(BASE + "work/rb/T02/failing/", "")
real = re.sub(r"\bin \d+(\.\d+)?s\b", "in 0.XXs", real)
real = "\n".join(ln.rstrip() for ln in real.rstrip("\n").split("\n"))
assert "scratchpad" not in real and "/tmp/" not in real

# ------------------------------------------------------------------ the section
files = [
    "analyst-iv-diagnose/tests/test_ledger.py",
    "analyst-iv-diagnose/tests/test_reader_text.py",
    "analyst-iv-diagnose/tests/test_reader_docx.py",
    "analyst-iv-diagnose/tests/test_reader_table.py",
    "analyst-iv-diagnose/tests/test_inputs.py",
]
tests_cmd = "tests/test_ledger.py tests/test_reader_text.py tests/test_reader_docx.py tests/test_reader_table.py tests/test_inputs.py"
lint_cmd = (
    "src/analyst_iv_diagnose/errors.py src/analyst_iv_diagnose/vocab.py src/analyst_iv_diagnose/ledger.py "
    "src/analyst_iv_diagnose/readers/text.py src/analyst_iv_diagnose/readers/docx.py "
    "src/analyst_iv_diagnose/readers/table.py src/analyst_iv_diagnose/inputs.py "
    "tests/test_ledger.py tests/test_reader_text.py tests/test_reader_docx.py tests/word.py "
    "tests/test_reader_table.py tests/test_inputs.py"
)
add_files = " ".join(
    P + p
    for p in (
        "src/analyst_iv_diagnose/errors.py", "src/analyst_iv_diagnose/vocab.py", "src/analyst_iv_diagnose/ledger.py",
        "src/analyst_iv_diagnose/readers/text.py", "src/analyst_iv_diagnose/readers/docx.py",
        "src/analyst_iv_diagnose/readers/table.py", "src/analyst_iv_diagnose/inputs.py",
        "tests/test_ledger.py", "tests/test_reader_text.py", "tests/test_reader_docx.py", "tests/word.py",
        "tests/test_reader_table.py", "tests/test_inputs.py",
    )
)

limits_old = T[T.index("**Limits.**"):]
messages_bullet = [b for b in limits_old.split("\n") if b.startswith("- The messages of the `csv` module")][0]
not_built = [b for b in limits_old.split("\n") if b.startswith("- Not built here:")][0]
nothing_pass = [b for b in limits_old.split("\n") if b.startswith("- None of the contract's 165")][0]
scaffold_old = [b for b in limits_old.split("\n") if b.startswith("- The scaffold's own tests")][0]
nothing_net = [b for b in limits_old.split("\n") if b.startswith("- Nothing here needs the network")][0]
assert "these five files" in scaffold_old
scaffold = scaffold_old.replace("a private copy that held these five files beside the scaffold", "a private copy that held the files of this task beside the scaffold")
assert "five" not in scaffold

why = (
    "**Why.** Every file of a run goes in through one door, and nothing after it can tell a table that was read whole from one that was read in part or guessed, so the door is strict and all or nothing: the first problem of any file ends the run, with the file and the fix named, before a model is asked anything (design 4 and 10, contract 2.1 and 2.3). "
    "This task builds the door and what it stands on. `errors.py` holds the one exception that every reader raises, `vocab.py` the two closed vocabularies (the trust of a fact and the unit of a number) that the ledger and the later checks of figures agree on, and `ledger.py` the numbered facts that every sentence of a diagnosis has to cite: E1, E2, ... in the order given, never renumbered, each with its file and its place in the file. "
    "Three readers turn bytes into facts or a table. `readers/text.py` reads a text or Markdown brief as one fact per paragraph, and holds the two helpers that every reader shares, one that refuses what is not text and one that removes what nobody should see. `readers/docx.py` reads the paragraphs and the table cells of a Word brief with the standard zip reader and `defusedxml`, and refuses a file whose text depends on how it is viewed (tracked changes, hidden text). `readers/table.py` is the strict reader that every CSV role arrives through: slice 1's CSV reader with its refusals and their words kept and its reading of the rows rewritten, so that a file is read to its end whatever its size and no cell is judged. "
    "`inputs.py` is the door itself: slice 1's, with the images and the picture phase dropped and the CSV branch made a table from role to reader. The project owns all of these files and none of them imports slice 1; each one that derives from slice 1's plan tree says so in its first lines."
)

filesblock = (
    "**Files.**\n"
    "- Create: `analyst-iv-diagnose/tests/test_ledger.py`, `analyst-iv-diagnose/tests/test_reader_text.py`, `analyst-iv-diagnose/tests/test_reader_docx.py`, `analyst-iv-diagnose/tests/test_reader_table.py`, `analyst-iv-diagnose/tests/test_inputs.py`, `analyst-iv-diagnose/tests/word.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/readers/docx.py`\n"
    "- Adapted from slice 1's plan tree (the first lines of each file name its origin and what it keeps): `analyst-iv-diagnose/src/analyst_iv_diagnose/errors.py` and `vocab.py` (whole), `ledger.py` (without four helpers that no module of this project reads), `readers/text.py` (`clean_text` and two constants kept, `decode_text` and `read_text` adapted), `readers/table.py` (from `readers/csv.py`) and `inputs.py`\n"
    "- Modify: nothing"
)

depends = (
    "**Depends on.** T00 (the package and its environment, with `defusedxml`; `readers/__init__.py`; `tests/__init__.py`, which makes `tests.word` importable; and the guard of `tests/conftest.py`, which keeps every test of this task off the network)."
)

step1 = (
    "### Step 1 — write the failing tests\n\n"
    "Every file the tests read is built by the tests: a CSV is a bytes literal, a file that weighs 20 million bytes is a sparse one (the filesystem stores its length and not its bytes), and a Word file is made by `tests/word.py`, a zip that holds the one part the reader reads, `word/document.xml`, so nothing binary is committed and nothing needs a key or the network. "
    "The ids of the ledger's entries are written in the ledger's own test and nowhere else: the door's tests compare the facts, and the ledger with `build_ledger(facts)`, so that the numbering stays the ledger's. "
    "The five files collect 7, 6, 15, 18 and 25 tests, in the order of the table (a parametrized test counts once for each of its rows).\n\n"
    + table
)

blocks_tests = "\n\n".join(f"@@FILE {f}@@" for f in (
    TST + "test_ledger.py", TST + "test_reader_text.py", TST + "word.py", TST + "test_reader_docx.py",
    TST + "test_reader_table.py", TST + "test_inputs.py"))

step2 = (
    "### Step 2 — run them and watch them fail\n\n"
    "```bash\n# expect: fail\npython -m pytest " + tests_cmd + " -q\n```\n\n"
    "```text\n" + real + "\n```\n\n"
    "The run stops at collection because each of the five files imports a module of this task that does not exist yet: `analyst_iv_diagnose.ledger` for the ledger's tests and `analyst_iv_diagnose.errors` for the other four,, which is the right failure. `tests/word.py` is already there: it is the helper of the tests, and it imports nothing of the project."
)

step3_intro = (
    "### Step 3 — write the implementation\n\n"
    "Each source file that derives from slice 1's plan tree names its origin in its first lines and says which of its definitions are kept as written, which are adapted and which are left out, so that a reader can compare it with the original by hand; `readers/docx.py` is written for this project and has no origin line. Every file is quoted whole. "
    "`errors.py` and `vocab.py` are slice 1's, whole. `ledger.py` is slice 1's without the four helpers that no module of this project reads (`MAX_FACTS`, `place`, `short_label` and `sentences`). "
    "`readers/text.py` holds the two helpers that every reader shares: `decode_text` (it drops a byte-order mark and refuses bytes that are not UTF-8 and a NUL; adapted) and `clean_text` (it removes control and invisible characters and makes no-break spaces ordinary; kept as written). It reads a brief as one fact per paragraph, without typing a paragraph as a number with a unit and without counting the facts. "
    "`readers/docx.py` reads the paragraphs and the table cells of the body, one fact each, and counts the pictures; it refuses tracked changes and hidden text, because such a file has no one text to quote, caps the text part once unzipped, and does not read a text box, a header, a footer, a comment or an equation. "
    "`readers/table.py` keeps the checks of the header and of the widths and the words of every refusal, and rewrites the reading of the rows: the standard `csv` module in strict mode, cells cleaned, blank rows left out, rows numbered as a spreadsheet numbers them, no cap on rows or columns, no per-player file and no number judged. "
    "`inputs.py` keeps the guards of a path and the all-or-nothing rule, in two phases, cheapest first: the names are compared, then every path is checked and its bytes are read once, in the order of the roles, and only then does each file go to the reader that its role names, so that the first problem of any file ends the run. "
    "A Word brief has no text to read header lines from, so its entry in `texts` is the empty string with its key present, and a role that was not given is not in the result; `Role`, `ROLES`, `READER_OF`, `Inputs` and `Table` have the names, types and field order that the later tasks import. "
    "The files come in the order of their imports, each after the modules it imports."
)

blocks_src = "\n\n".join(f"@@FILE {f}@@" for f in (
    SRC + "errors.py", SRC + "vocab.py", SRC + "ledger.py", SRC + "readers/text.py", SRC + "readers/docx.py",
    SRC + "readers/table.py", SRC + "inputs.py"))

step4 = (
    "### Step 4 — run the tests and lint and watch them pass\n\n"
    "```text\n$ python -m pytest " + tests_cmd + " -q\n.............................................                            [100%]\n45 passed in 0.XXs\n```\n\n"
    "```text\n$ ruff check " + lint_cmd + "\nAll checks passed!\n```\n\n"
    + cut(T, "The whole suite and the linter over everything built so far", "### Step 5").rstrip("\n")
)

step5 = (
    "### Step 5, evidence (a record, not a step)\n\n"
    "@@MUTATIONS@@\n"
    "The changes are to `errors.py` (the base class and the keyword-only mark, the problems dropped, cut to the first, reversed or kept as another type, the message lost or prefixed), to `vocab.py` (each trust level and each unit left out, a misspelt one added, the order), to `ledger.py` (the pattern of an id loosened in five ways, each check of a fact left out or weakened, the numbering from 0 or by one too many, an id looked up or tested the wrong way, `extended` and `withhold` (the id it starts from, each field it destroys, the entries it takes, an id it does not know), the order and the keys of the JSON, the line of an entry and each field of it that could add a line, the word for a withheld one), to the text reader (the decoding, the byte-order mark, the offset and the words of each refusal, each class of character that is kept or removed, each way a line or a paragraph ends, the numbering of the paragraphs and the fields of a fact), to the Word reader (the ZIP signature, the cap of the text part and each way of reading it, each error that is turned into a refusal, each kind of tracked change and each value of a vanish mark, the cleaning and the joining of text, the numbers of paragraphs, rows and columns, the order of the body, the pictures and the fields of a fact), to the helper that writes the Word files, to the strict reader (the `csv` module not strict, cells not cleaned, a blank row kept, rows numbered another way, a cap on rows or on columns, bytes repaired before the decoding, each check of the header, of the widths and of an empty file left out or made forgiving, and each definition kept from slice 1: a count, a delimiter, the letters of the columns, the words of a refusal) and to the door (each check of a path left out or moved, each limit and its words, each class of character of a name, changed in its constant and again where it is used, and what each reader makes of its file). "
    "Of the 71 tests, 68 are the only test that refuses at least one of the changes; the other three repeat a refusal that another test also gives: the not-UTF-8 and the NUL rows of the text reader (the table reader's rows give the same refusals, since both read through `decode_text`) and the not-a-zip row of the Word reader (the door's row for a Word file that its reader refuses pins the same words).\n"
    "*Mutation evidence.* Of the 31 that no test refuses, four are equivalent to the code under the tests: the keyword-only mark of `problems` (its one caller passes it by keyword), a type alias (it has no effect at run time) and two ways of reading the text part of a Word file past its cap (only a text part of about 20 MB tells them from the code, and the test lowers the cap to 100 instead of building one). The other 27 are gaps, each a case that no row holds: in `errors.py`, the base class, the type of `problems` and the problems of an error that has none; in `vocab.py`, the order of the trust levels and the two units that a sentence may use and an entry may not; in `ledger.py`, that a fact is frozen and keyword-only and that the entries are a tuple; in the Word reader, a text part of exactly the cap, the value of the cap, a zip with an unsupported compression or an encrypted one, a tracked move (`moveFrom` and `moveTo`), the words of the fix in the two refusals, the cleaning of text, a paragraph of several runs (Word splits a paragraph into runs at each change of format, so this is the gap most likely to matter), a cell of several paragraphs, a document with no body and the label of a fact; and in the definitions kept from slice 1, the tab and the pipe as delimiters, a delimiter in the first column of a header of several columns, and the backslash, `<` and `>` in a name.\n"
    "Nine rows that a fuller set of tests would hold are not in the task. Three are redundant, and every change that one of them would refuse is refused without it: a header and cells that are cleaned (the check of a header is refused by the three rows of the header, and the cleaning of cells by two rows), a CSV file one byte over its limit (the limit is refused by the Word and the text rows and by the test that shows that nothing is read) and a table given alone to the door (a table kept under the wrong key is refused by the two rows of the six roles). Six are not redundant and are left out all the same: the tab and the pipe as a delimiter, a delimiter in the first column of a header of several columns, and the backslash, `<` and `>` in a name. The definitions that they would guard (`_DELIMITERS`, `_check_header`, `_FORGEABLE`) are slice 1's text, kept as written, and the six changes that a row of each would refuse are in the list above as gaps."
)

step6 = (
    "### Step 6 — commit\n\n"
    "```bash\n(\n  cd \"$(git rev-parse --show-toplevel)\" &&\n  git add " + add_files + " &&\n"
    "  git commit -m \"feat(analyst-iv-diagnose): the door, the ledger and the readers of its files\"\n)\n```"
)

limits = "\n".join([
    "**Limits.**",
    not_built,
    "- A definition that a derived file keeps as written is no longer compared with slice 1's: the first lines of the file name its origin, so that a reader can compare by hand, and the rows of this task guard what each definition does, apart from the gaps that Step 5 lists. The helpers `decode_text` and `clean_text` are tested through `read_text`, and `read_docx` has tests of its own, besides all being used by the table reader and the door. A test file adapted from slice 1's has no header, so a fix to a slice 1 test is not carried over by anything.",
    "- Left out, each because nothing would break or be missed without it: the three redundant rows listed in Step 5, and a test that pins `ROLES` or `READER_OF` by name (every row of the door's tests goes through both, and a rename fails at collection). The six rows that would guard the tab, the pipe, a delimiter in the first column of a header of several columns and the three signs of a name are left out although a change to each is refused by no test (Step 5); the slice 1 tests of those definitions are not run here.",
    "- The Word reader reads the paragraphs and the table cells of the body and nothing else: a text box, a header, a footer, a comment and an equation are not read and not looked for, and a picture is counted. The Word files of the tests are hand-built zips of the one part the reader reads, and none was written by Word, so what a real file holds beyond that is not tested.",
    "- `read_text` does not count the facts of a brief and does not type a paragraph as a number: a brief of very many short paragraphs is not refused when it is read (the bounds that are left are the 20,000,000 bytes of the file and the limit of the rendered ledger, applied later), and a paragraph that is only a number is read as text, with no value.",
    messages_bullet,
    nothing_pass,
    scaffold,
    nothing_net,
])

out = "\n\n".join([
    "## Task T02 — The door: ledger, readers and inputs",
    why,
    filesblock,
    depends,
    step1,
    blocks_tests,
    step2,
    step3_intro,
    blocks_src,
    step4,
    step5,
    step6,
    limits,
]) + "\n"
open(BASE + "work/rb/T02/tpl/T02.tpl.md", "w").write(out)
print(len(out.split("\n")), "lines in the template")
