import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F17")
from rep import rep

BOTH = [
 # Files
 ("and 35 rows are new (477 in all); of the 241 rows",
  "and 35 rows are new (477 rows); slice 1's plan went on after the state that these tests come from (`d9a6907`) and its branch (`0f35ba6`) added 36 rows to this file from a mutation run of its own, of which 35 are carried as written (27 put the character next to each range of blank characters to `is_blank`; 8 are the quotient that Python prints with an exponent, two references of 5,000 digits, `1.5e3 million`, `0.40 pp` and three cells) and 1 is not carried (see Limits), so that the file holds 512 rows; of the 241 rows"),
 # Step 1 counts
 ("The two files hold 36 tests and 674 rows", "The two files hold 36 tests and 709 rows"),
 ("18 tests of 477 rows for the number matcher", "18 tests of 512 rows for the number matcher"),
 # narrative table
 ("| `test_scan_reads_each_number_as_it_is_written` (45 rows) |", "| `test_scan_reads_each_number_as_it_is_written` (46 rows) |"),
 ("a fraction is its quotient, a unit makes a figure of `x99%`;",
  "a fraction is its quotient (with no decimals when Python prints it with an exponent, `10000000000000000/1`), a unit makes a figure of `x99%`;"),
 ("A number read at another value, sign or decimals; the digits of an id",
  "A number read at another value, sign or decimals (an exponent taken for decimals); the digits of an id"),
 ("| `test_a_character_is_blank_when_it_draws_as_nothing_or_as_a_blank` (36 rows) |", "| `test_a_character_is_blank_when_it_draws_as_nothing_or_as_a_blank` (63 rows) |"),
 ("and false for a letter, a digit, a space, a no-break space, an accent and a hyphen. | A character that hides a digit from the scan (a zero-width space inside `4.60%`) taken for text, or a letter or a space taken for a blank. |",
  "and false for a letter, a digit, a space, a no-break space, an accent and a hyphen, and for the character next to each range (27 rows: a registered sign, a Hangul vowel, a Mongolian digit; one that is not assigned or is a format character is left out). | A character that hides a digit from the scan (a zero-width space inside `4.60%`) taken for text, or a letter or a space taken for a blank; a range that runs one code point too far, so that a character that draws something is hidden from the scan and written as `\\uXXXX` in the report. |"),
 ("| `test_a_character_reference_is_written_out_however_many_digits_it_has` (4 rows) |", "| `test_a_character_reference_is_written_out_however_many_digits_it_has` (6 rows) |"),
 ("with or without its semicolon and zeros in front of a small number. | A brief or a text with one long reference stopping the run in the library's decoder, or a reference that hides a digit left unread. |",
  "with or without its semicolon and zeros in front of a small number, a reference of 5,000 zeros (the number 0, written U+FFFD) and one of 5,000 nines beside a reference of seven digits that is a character (U+10FFFD). | A brief or a text with one long reference stopping the run in the library's decoder, or a reference that hides a digit left unread; a reference of zeros only written as no digit, or one of seven digits written as no character. |"),
 ("| `test_digits_that_are_no_number_are_kept_whole_and_match_nothing` (8 rows) |", "| `test_digits_that_are_no_number_are_kept_whole_and_match_nothing` (9 rows) |"),
 ("(`400_0000`, `400__000`, `1_23`) are one figure that cannot be compared.", "(`400_0000`, `400__000`, `1_23`) and a number with an exponent and a size (`1.5e3 million`) are one figure that cannot be compared."),
 ("| `test_a_sentence_figure_matches_an_entry_only_at_the_rounding_it_states` (77 rows) |", "| `test_a_sentence_figure_matches_an_entry_only_at_the_rounding_it_states` (78 rows) |"),
 ("(35.4% matches the fraction 0.354, 35.40% does not), points are not percent,", "(35.4% matches the fraction 0.354, 35.40% does not, and nor does `0.40 pp` for a document that writes `0.4 pp`), points are not percent,"),
 ("| `test_a_cell_is_read_as_one_number_or_kept_as_text` (17 rows) |", "| `test_a_cell_is_read_as_one_number_or_kept_as_text` (20 rows) |"),
 ("a true minus, `.5`, `5 %`, `about 5%` and `<0.001`; it keeps as text `NaN`, `1_000`, `1e3`, a date, full-width digits, `1.`, a number of 401 digits and a sentence that holds figures.",
  "a true minus, a hyphen-minus (`-5`), `.5`, `5 %`, `about 5%`, `<0.001` and a number of 80 digits, the longest cell that is one number; it keeps as text `NaN`, `1_000`, `1e3`, `24X7`, a date, full-width digits, `1.`, a number of 401 digits and a sentence that holds figures."),
 ("or a number kept as text. |", "or a number kept as text (a hyphen-minus not read as a sign, a letter between digits read as a number format, a limit off by one). |"),
 # Step 5
 ("The row of a hexadecimal reference of 5,000 digits was cut from `test_a_character_reference_is_written_out_however_many_digits_it_has` as well, which keeps 4 rows:",
  "The row of a hexadecimal reference of 5,000 digits was cut from `test_a_character_reference_is_written_out_however_many_digits_it_has` as well, which keeps 6 rows:"),
 ("With the fallback left out the three rows of a decimal reference of 5,000 digits or more fail and the hexadecimal row passes, and with a long decimal reference kept as written two of them fail;",
  "With the fallback left out the five rows of a decimal reference of 4,301 digits or more fail and the hexadecimal row passes, and with a long decimal reference kept as written three of them fail;"),
 # Limits
 ("- The changes of Step 5 are hand-made and not exhaustive, and the rows that were cut (the three and the row of `test_figures.py`",
  "- Slice 1's plan added 36 rows to `test_figures.py` after the state these tests come from (its commits `e2646f1` and `3436a01`, from a mutation run of its own). Each was read against the code of this task and 35 are carried as written, so that none of the code that the rows guard is left to the tests of the earlier state: a range of blank characters that runs one code point too far (widening `(0xFFA0, 0xFFA0)` to `(0xFFA0, 0xFFA1)` passed every test of the first state), the decimals of a quotient that Python prints with an exponent, a reference of zeros or of seven digits beside a long one, a number with an exponent and a size, the decimals of a figure in points, a hyphen-minus, a letter between digits and the longest cell. The one that is not carried, `next-to-U+FFF9`, puts a format character to the range that ends at U+FFF8: U+FFF9 is blank through its category whatever the ranges hold, so a range that runs to it changes nothing, and the row of a format character outside the ranges keeps the category rule. Of the 34 changes that widen a range by one code point at its low or its high end, 27 are refused each by the row of the character it adds, and 7 change nothing (six add a code point that no character has been assigned, one adds U+FFF9) and are not in the list of Step 5. The row of a hexadecimal reference of 5,000 digits of slice 1 stays cut (Step 5), and the other rows that slice 1 cut or changed before the first state are counted under Files.\n- The changes of Step 5 are hand-made and not exhaustive, and the rows that were cut (the three and the row of `test_figures.py`"),
]
rep("T19.tpl.md", BOTH)
rep("T19.md", BOTH + [
 ("The writers made **120 hand-made changes** to the code of this task", "The writers made **155 hand-made changes** to the code of this task"),
])
