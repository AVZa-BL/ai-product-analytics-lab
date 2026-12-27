## Task T02 — The door: table reader, inputs and the copy-drift scan

**Why.** Every file of a run goes in through one door, and nothing after it can tell a table that was read whole from one that was read in part or guessed, so the door is strict and all or nothing: the first problem of any file ends the run, with the file and the fix named, before a model is asked anything (design 4 and 10, contract 2.1 and 2.3). This task builds its two parts. `readers/table.py` is the strict reader that every CSV role arrives through: slice 1's CSV reader with its refusals and their words kept and its reading of the rows rewritten, so that a file is read to its end whatever its size and no cell is judged. `inputs.py` is the door itself: slice 1's, with the images and the picture phase dropped and the CSV branch made a table from role to reader. The task also adds the scan that keeps a copy honest (design 3 and 11): the first thirty lines of a copied file name its slice 1 file and the definitions it kept, each with a hash of slice 1's source of it, and a test fails when slice 1 changes one of them, so that a fix made to slice 1 cannot pass the copy by. These are the first two copies, so this task writes the scan; every later copy needs a header and nothing else.

**Files.**
- Create: `analyst-iv-diagnose/tests/test_reader_table.py`, `analyst-iv-diagnose/tests/test_inputs.py`, `analyst-iv-diagnose/tests/test_copy_drift.py`
- Copy from slice 1: `analyst-iv-diagnose/src/analyst_iv_diagnose/readers/table.py` (from `analyst-iv/src/analyst_iv/readers/csv.py`, adapted), `analyst-iv-diagnose/src/analyst_iv_diagnose/inputs.py` (from `analyst-iv/src/analyst_iv/inputs.py`, adapted)
- Modify: nothing

**Depends on.** T00 (the package and its environment, `readers/__init__.py`, and the guard of `tests/conftest.py`, which keeps every test of this task off the network; `tests/__init__.py` and `tests/conftest.py` are also the two files that the last test of this task holds to slice 1's).

### Step 1 — write the failing tests

Every file the tests read is built by the tests: a CSV is a bytes literal, a file that weighs 20 million bytes is a sparse one (the filesystem stores its length and not its bytes), and a Word file is made with python-docx, so nothing binary is committed and nothing needs a key or the network. The ids of the ledger's entries are not written in any test: the door's tests compare the facts, and the ledger with `build_ledger(facts)`, so that the numbering stays the ledger's. The drift test reads slice 1 as text, from the folder beside this project, and never imports it: most of its modules need packages that this project does not install.

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_a_file_that_cannot_be_read_exactly_is_refused` (11 rows) | A file that cannot be read exactly is refused whole, the message starts with the file's name and holds the words of the contract: bytes that are not UTF-8 (with the offset of the first), a NUL, nothing but blanks and invisible characters, a header and no row, a semicolon-separated file, a quote that is never closed (and the row it is in), text after a closing quote (the row of the record, not the physical line, since an earlier record holds a line break), a column with no name (its letter), a repeated column name, a field over the size limit of the `csv` module, and a short row after a blank row and a quoted line break (numbered as a spreadsheet numbers rows). The other delimiters, tab and pipe, have no row of their own: their words are in a constant that the copy-drift test holds to slice 1's. | A table that is guessed or read in part: a bad byte replaced by a mark, a NUL deleted, a quote that swallows the rest of the file, a header with a hole, a row number that is a text line number. Each reaches the readout as a figure that the sender cannot find in the file they hold. |
| `test_a_file_with_many_bad_rows_lists_twenty_of_them` | Twenty-five rows of the wrong width give one refusal that counts all of them and quotes the first, and `InputError.problems` keeps twenty, the first and the last of the twenty checked. | A refusal that lists every bad row of a large file, one that stops counting at twenty, or one that is a row off. |
| `test_a_normal_export_is_kept_whole_whatever_its_wrapping` (5 rows) | A table that parses is kept as it is: a byte-order mark before a quoted header, CRLF line ends and quoted thousands; a lone CR line end and no final newline; blank rows (above the header, between rows, at the end, or of empty cells) left out, and a quoted line break kept inside its cell; an empty cell kept in its place; a decimal comma and a column named like a player id kept as text, and cells cleaned (the no-break spaces around a value go). | A row or a cell lost, a byte-order mark left in the name of the first column (the column would not be found), a thousands separator or a decimal comma interpreted here (the reader of a table that has numbers refuses a comma decimal, and says why), or a column that looks like a player id sending the file down slice 1's per-player path. |
| `test_a_table_is_read_to_its_end_whatever_its_size` | A table of 31 columns and 101 rows is read whole, and a broken record after the 101st row (row 103) is still refused. | Slice 1's caps (100 rows and 30 columns) or any cut that stops at some row: a daily breakdown by segment can have more rows than that, and a reader that stops would let a bad tail pass unseen. |
| `test_a_bad_input_refuses_the_whole_run` (19 rows) | Each refusal of the door, with its message, the other files being good: a folder; a file name with a control character, an invisible format character, a surrogate (what Python makes of a byte that is not UTF-8) or a quote; a name with no suffix, a header from a Word file, a brief from a CSV file, a table from a Markdown file; a file that is not there and a name too long for the system to look up; an empty file; a link to a file; a Word file and a text file one byte over 20,000,000 bytes, and a text file of exactly that size (read, and refused by its reader for its NUL); a table and a Word file that their readers refuse; two inputs with one file name in two folders. The backslash, `<` and `>` have no row of their own: they are refused by the same constant as the quote, which the copy-drift test holds to slice 1's. | The first problem of any file must end the run, naming the file and the fix: a link read as the file it points to, a name that can forge a line of the prompt or of the report, a size limit that is a byte off, a refusal of a reader that the door swallows, or evidence cited by a name that two files share. |
| `test_a_path_that_cannot_be_used_is_refused_before_any_file_is_parsed` | Every path is checked before any file is parsed: a header that no reader would accept is given first and a folder is given as the players file, and the refusal is the folder's. | A door that parses each file as it goes and spends its work on one before it finds that another input is unusable. |
| `test_a_pipe_is_refused_and_not_waited_for` | A named pipe passed as a table is refused as not a regular file; the read runs in a thread that is given ten seconds, so a door that waits fails the test and does not hang it. | A run that hangs on a pipe, or on a device such as `/dev/zero`, which never ends. |
| `test_a_file_over_its_limit_is_refused_without_being_read` | A CSV file of 20,000,001 bytes is refused from its size alone: `Path.read_bytes` is replaced by a function that fails the test. | A door that reads the bytes, of whatever size the sender chose, before it looks at the size. |
| `test_the_six_roles_become_records_tables_texts_and_one_ledger` (2 rows) | All six roles at once, handed over in the reverse of their order, with a Markdown brief and with a Word brief: one record per file (name, kind, size and sha256) in the order of the roles; one table per CSV role; the decoded text of the header and of the brief (the Word brief's is empty, its key present); the facts of the brief alone (its paragraphs, and the cells of a Word table) and a ledger that is built from exactly those facts; and the note that the two pictures of the Word brief were not read. A macOS name with a narrow no-break space, a suffix in capitals and a folder named with a backslash are no reason to refuse a file. | A record that holds the hash, the size or the kind of something else, roles read in the order the sender gave them, a table kept under the wrong key, the lines of the header taken as facts, a Word brief with no key in `texts` (a later step could not tell it from no brief), a ledger that is not the numbering of the facts, a name refused for a space or a capital. |
| `test_only_the_roles_that_are_given_are_in_the_result` | A Word brief on its own, with no picture: the result holds its key and nothing else, one fact, one entry and no note. | A key or a table for a role that was not given, or a note about pictures where there are none. |
| `test_nothing_that_slice_1_changed_or_a_copy_edited_goes_unseen` | Each file under `src/` that has a header (found by walking `src/`): the header names exactly one slice 1 file; every name it lists, as `same` or as `adapted`, carries the hash of slice 1's source of that definition; a definition listed as `same` is byte for byte slice 1's in the copy; a line among the first thirty that means to be a header line and is not read as one (a capital, a space before the colon) is an error; and the two copies of this task are found. | A fix made to slice 1 after the copy that never reaches it, a kept definition that was edited, a misspelt key that would switch the scan off for one file, or a scan that passes because it found nothing to scan. |
| `test_a_support_module_of_the_tests_that_slice_1_has_too_is_slice_1s_byte_for_byte` | Every file of `tests/` that is not a test and that slice 1's `tests/` has too (`conftest.py`, with the guard that keeps a test off the network, and the empty `__init__.py`) is slice 1's byte for byte: a copy of a whole file has no header to carry a hash. | A guard edited to let one test out, or a fix of the guard in slice 1 that never arrives. |

@@FILE analyst-iv-diagnose/tests/test_reader_table.py@@

@@FILE analyst-iv-diagnose/tests/test_inputs.py@@


### Step 2 — run them and watch them fail

```bash
# expect: fail
python -m pytest tests/test_reader_table.py tests/test_inputs.py tests/test_copy_drift.py -q
```

```text

==================================== ERRORS ====================================
_________________ ERROR collecting tests/test_reader_table.py __________________
ImportError while importing test module 'tests/test_reader_table.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/lib/python3.12/importlib/__init__.py:90: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_reader_table.py:9: in <module>
    from analyst_iv_diagnose.readers.table import Table, read_table
E   ModuleNotFoundError: No module named 'analyst_iv_diagnose.readers.table'
____________________ ERROR collecting tests/test_inputs.py _____________________
ImportError while importing test module 'tests/test_inputs.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/lib/python3.12/importlib/__init__.py:90: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_inputs.py:23: in <module>
    from analyst_iv_diagnose.inputs import read_inputs
E   ModuleNotFoundError: No module named 'analyst_iv_diagnose.inputs'
=========================== short test summary info ============================
ERROR tests/test_reader_table.py
ERROR tests/test_inputs.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
2 errors in 0.XXs
```

The run stops at collection because `analyst_iv_diagnose.readers.table` and `analyst_iv_diagnose.inputs` do not exist yet, which is the right failure, since each of the first two files imports one of those modules at its top (the path of the interpreter's own import machinery, in the first line of each traceback, differs from machine to machine and is replaced in the quote by the usual system path). The drift test is not reached; run alone it fails on its last assertion, that the two copies are found, while its second test already passes, because `conftest.py` and `__init__.py` are slice 1's byte for byte since the scaffold.

### Step 3 — write the implementation

Both sources are slice 1's files with a header, in their first lines, that the drift scan reads: the file each comes from, the definitions it keeps byte for byte (`same`) and the ones it changes on purpose (`adapted`), each with the first eight hex digits of the sha256 of slice 1's source of it. Their diffs against slice 1's are longer than the files, so both are quoted whole. `readers/table.py` keeps the checks of the header and of the widths and the words of every refusal, and rewrites the reading of the rows: the standard `csv` module in strict mode, cells cleaned, blank rows left out, rows numbered as a spreadsheet numbers them, no cap on rows or columns, no per-player file and no number judged. `inputs.py` keeps the guards of a path and the all-or-nothing rule, in two phases, cheapest first: the names are compared, then every path is checked and its bytes are read once, in the order of the roles, and only then does each file go to the reader that its role names, so that the first problem of any file ends the run. A Word brief has no text to read header lines from, so its entry in `texts` is the empty string with its key present, and a role that was not given is not in the result; `Role`, `ROLES`, `READER_OF`, `Inputs` and `Table` have the names, types and field order that the later tasks import.

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/readers/table.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/inputs.py@@

### Step 4 — run the tests and lint and watch them pass

```text
$ python -m pytest tests/test_reader_table.py tests/test_inputs.py tests/test_copy_drift.py -q
.............................................                            [100%]
45 passed in 0.XXs
```

```text
$ ruff check src/analyst_iv_diagnose/readers/table.py src/analyst_iv_diagnose/inputs.py tests/test_reader_table.py tests/test_inputs.py tests/test_copy_drift.py
All checks passed!
```

The whole suite and the linter over everything built so far, which also run the tests of the scaffold, so that a file of this task that crosses one of its boundaries (it imports Referee, numpy, scipy or yaml, assigns to an attribute of a slice 1 module, or names the lab) fails here. The output is not quoted: it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **134 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. Every one was refused by at least one test.
The changes are to the strict reader (the `csv` module not strict, cells not cleaned, a blank row kept, rows numbered another way, a cap on rows or on columns, bytes repaired before the decoding, and each check of the header, of the widths and of an empty file left out or made forgiving), to what the copies kept of slice 1 and to the headers that name them (a count, a delimiter, a key misspelt, a hash mistyped, a header past the thirtieth line or deleted, an adapted definition listed as the same), to slice 1's own files and to the files of `tests/` that are its whole (a kept constant, a renamed function, a decorator, a line of `conftest.py`), and to the door (each check of a path left out or moved, each limit and its words, each class of character of a name, changed in its constant and again where it is used, and what each reader makes of its file). Each of the 45 tests is the only test that refuses at least one of the changes. Nine rows are not in the task, as redundant: the tab and the pipe as a delimiter, a pipe in a header of several columns, a header and cells that are cleaned, the backslash, `<` and `>` in a name, a CSV file one byte over its limit, and a table given alone to the door. Every change that one of them would refuse is refused without them: the delimiters, the check of a header of one column and the characters of a name are in definitions that the copy-drift test holds to slice 1's (`_DELIMITERS`, `_check_header`, `_FORGEABLE`), and the others by rows of the task (the check of the header by the three rows of the header, the cleaning of cells by two rows, the limit by the Word and the text rows and the test that shows that nothing is read, a table kept under the wrong key by the two rows of the six roles). A branch of the scan that no test reached, a walk over `tests/` for headers, is not in the task.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/readers/table.py analyst-iv-diagnose/src/analyst_iv_diagnose/inputs.py analyst-iv-diagnose/tests/test_reader_table.py analyst-iv-diagnose/tests/test_inputs.py analyst-iv-diagnose/tests/test_copy_drift.py &&
  git commit -m "feat(analyst-iv-diagnose): the door, the strict table reader and the copy-drift scan"
)
```

**Limits.**
- Not built here: the typed reading of the header and of the tables (periods, numbers, a comma decimal refused with its reason), the command line that names the files, and the limit of 400,000 characters on the rendered ledger (contract 3.6): it counts the entries that the pipeline adds, so the pipeline applies it, and the door does not. A `Table` keeps no row numbers (its shape is the one the later tasks import), so a later refusal that names a row names it by its place among the rows that are not blank, and is right when no blank row comes before it.
- What the copied helpers do beyond their wiring rests on the copy-drift scan, which holds the `same` definitions to slice 1's byte for byte, and on slice 1's own tests, which are not run here. The functions that are imported and not copied (`decode_text`, `clean_text`, `read_text`, `read_docx`) are not re-tested: the tests show that the door and the reader pass their refusals through and use what they return. The scan compares text, so it cannot see a change of behaviour in a function that a kept definition calls.
- Left out, each because nothing would break or be missed without it: the rows listed in Step 5 as cut, and a test that pins `ROLES` or `READER_OF` by name (every row of the door's tests goes through both, and a rename fails at collection). If a later task moves one of `_DELIMITERS`, `_check_header` or `_FORGEABLE` from `same` to `adapted`, the rows of its members come back with it.
- The scan watches the sources that carry a header and the support modules of `tests/` that slice 1 has too. A test file adapted from slice 1's has no header and is not watched, so a fix to a slice 1 test is ported when the fix it belongs to is (design 3).
- The messages of the `csv` module are quoted in three rows of the reader's tests; they are those of Python 3.12, the version of the project's pin, and another version that words them differently fails those rows, as it should. The two files of 20 million bytes and the name of 300 characters assume a filesystem that stores sparse files and refuses a long name with `ENAMETOOLONG`, as Linux and macOS do (not tried elsewhere), and the test of the pipe is skipped where `os.mkfifo` does not exist.
- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: the door reads the files, and nothing yet uses what it reads.
- The scaffold's own tests, which scan every file of `src/` and `tests/` for the lab's name, for Referee, numpy, scipy and yaml and for assignments to slice 1, were also run on a private copy that held these five files beside the scaffold, and passed; that run is not part of the replay, whose last command runs the whole suite.
- Nothing here needs the network, a key or a model. The changes of Step 5 are hand-made and not exhaustive.
