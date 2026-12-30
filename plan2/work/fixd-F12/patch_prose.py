import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
import secpatch as sp

T02 = str(sp.P2 / "sections" / "T02.md")
r = lambda old, new, count=1: sp.replace_text(T02, old, new, count)

# Why
r("and refuses a file whose text depends on how it is viewed (tracked changes, hidden text).",
  "and refuses a file whose text depends on how it is viewed (tracked changes, text marked hidden).")
# Step 1 counts
r("The five files collect 7, 6, 16, 17 and 25 tests,", "The five files collect 8, 6, 38, 19 and 25 tests,")

# test table: the fact row, new after test_fact_validation
r("| `test_json_and_render` |",
  "| `test_a_fact_cannot_be_changed` | A fact is frozen: assigning to one of its fields raises `FrozenInstanceError`. | A fact that a later step changes after it was read, so that the ledger and the report quote a text that the file does not hold. |\n"
  "| `test_json_and_render` |")

# docx rows
old_pic = "| `test_a_file_that_is_not_a_word_brief_is_refused_with_the_fix` (11 rows) |"
r(old_pic,
  "| `test_what_a_paragraph_reads_as_is_what_a_person_sees` (7 rows) | What the runs of a paragraph make of its text: the runs of one word are joined with no space (Word starts a new run at each change of format or of spelling, also inside a word: `iO`, `S fell 12.0` and `7%` read `iOS fell 12.07%`); the text is cleaned as a text file's is (a no-break space becomes a space, a zero-width space goes); a tab, a positional tab, a line break and a carriage return are each one space; a non-breaking hyphen is a hyphen. | A quote of a correct sentence that is refused because the brief reads `fell8% week over week` (a tab), `week.iOS looks worst.` (a line break) or `weekover-week` (a hyphen), or because a word that Word split reads `f ell`; a no-break space that keeps a figure from matching the sender's own. |\n"
  "| `test_the_body_is_read_through_content_controls_and_a_cell_keeps_its_paragraphs` (5 rows) | The paragraphs of a cell are one fact with a line feed between them (`iOS` and `3.4` read `iOS` and `3.4` on two lines), and a tab stop in the properties of a paragraph is no tab; a content control of the body (`w:sdt`) is read through, its paragraphs numbered in file order with the others; content controls inside each other hold a table and a paragraph; a row and a cell of a table can sit in a content control. | A brief kept in a content control (a form field or a template) that is refused as `has no text` or read in part with no refusal; a cell whose two paragraphs read as one run of words; a stray space for each tab stop. |\n"
  "| `test_a_file_that_is_not_a_word_brief_is_refused_with_the_fix` (15 rows) |")
r("a text part whose compressed bytes are damaged, a document with no text, a tracked insertion, a tracked deletion, hidden text and hidden text that is switched on with a value: each is refused as an `InputError` whose message says which of these it is.",
  "a text part whose compressed bytes are damaged, a document with no text, a document with no body, a tracked insertion, a tracked deletion, hidden text (`w:vanish`), hidden text that is switched on with a value, `w:specVanish`, `w:webHidden` and a `w:vanish` on a paragraph mark: each is refused as an `InputError` whose message says which of these it is.")
r("a brief whose text depends on how it is viewed (which version of a tracked change? the hidden words quoted for all to read);",
  "a brief whose text depends on how it is viewed (which version of a tracked change? words marked hidden, by any of the three marks of a run or of a paragraph mark, quoted for all to read); a document with no body that ends in a traceback and not in `has no text`;")
r("| `test_a_vanish_mark_that_is_switched_off_is_not_hidden_text` (3 rows) | A `w:vanish` whose value is `0`, `false` or `off` is no hidden text, and the paragraph is read. | A file saved with its hidden-text mark switched off and refused as hidden: an honest brief sent back. |",
  "| `test_a_hidden_text_mark_that_is_switched_off_is_not_hidden_text` (9 rows) | A `w:vanish`, a `w:specVanish` and a `w:webHidden` whose value is `0`, `false` or `off` is no hidden text, and the paragraph is read. | A file saved with a hidden-text mark switched off and refused as hidden: an honest brief sent back. |")

# table reader row
r("| `test_a_file_that_cannot_be_read_exactly_is_refused` (11 rows) |", "| `test_a_file_that_cannot_be_read_exactly_is_refused` (13 rows) |")
r("a header and no row, a semicolon-separated file, a quote that is never closed",
  "a header and no row, a semicolon-separated, a tab-separated and a pipe-separated file, a quote that is never closed")
r(" The other delimiters, tab and pipe, have no row of their own: their words are entries of the same constant, which the semicolon row reads but does not tell apart from them (Step 5). |",
  " |")
r("A table that is guessed or read in part: a bad byte replaced by a mark, a NUL deleted, a quote that swallows the rest of the file, a header with a hole, a row number that is a text line number.",
  "A table that is guessed or read in part: a bad byte replaced by a mark, a NUL deleted, a quote that swallows the rest of the file, a header with a hole, a row number that is a text line number, a tab-separated export (the likeliest file that is not a CSV) read as a table of one column.")
