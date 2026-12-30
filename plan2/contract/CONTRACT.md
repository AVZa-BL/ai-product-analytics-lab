# Analyst's IV Diagnose: the interface contract for the task writers

Slice 2, package `analyst_iv_diagnose`. This file sits beside the stub package `src/analyst_iv_diagnose/` (37 modules, every function body `raise NotImplementedError`, checked as running code: section 13). The stubs say what code can say: names, types, signatures and the tables that are data. This file says the rest: the command line and exit codes, the schemas the model is asked for, the typed sentence, the file formats, the replay file, the layout of the report, every fixed text and refusal, the gate line, the blockers, the module map with the order of creation, and where the stubs differ from the writers' notes. Where the committed design and contract (`analyst-iv-diagnose/docs/design/`) are silent, this file takes a default and section 12 lists each one for the owner.

Parts of this file are spliced from the data they describe by a one-off script and compared with their source before the file was written (section 13); a spliced block is marked `(spliced from <source>)`.

## 0. How to read this file

### 0.1 Which source wins

When two sources disagree, in this order:

1. the scope of the task in the task list (what it builds, what it must not touch);
2. the committed contract and design, for every rule, list, text and number they state;
3. this file, for the refinements of section 11 (each follows a plan decision) and the defaults of section 12;
4. the stub package, for names, types and signatures;
5. the writers' notes of a task, for shapes only: a name or a shape in a note that differs from a stub follows the stub (section 11 lists the known cases).

A writer who finds a difference that is not listed says so in the result of the task. Nobody settles one silently.

### 0.2 Rules for every committed text

These bind `src/`, `tests/`, the README and the examples, docstrings and comments included.

1. Nothing names `analytics_lab`. Nothing imports `referee`, `numpy`, `scipy` or `yaml`. Slice 2 uses nine modules of slice 1 and no other: `vocab`, `errors`, `ledger`, `fence`, `problems`, `proposers`, `repair`, `readers.text`, `readers.docx`. They must load with `referee`, `numpy`, `scipy`, `yaml` and `anthropic` set to `None` in `sys.modules`. Slice 2 never assigns to an attribute of an `analyst_iv` module.
2. No committed text cites a section number of the design, the contract or the plan. Rule ids `D1` to `D19`, frame ids `F1` to `F6`, problem codes and entry names are data and may be written. The two fixed `gate.state` texts that print `(9.1)` are quoted as the contract writes them; see section 12, item 1.
3. Ids of entries (`E1`, `E2`, ...) are assigned by the `Ledger`, never typed. Code finds an entry by its location (`locations.make(...)`, then the ledger); a test and a replay find ids the same way, so no id is a literal.
4. Any size written in a text says "estimate".
5. Every file ends with exactly one newline.
6. No network, no API key and no real model call anywhere; the model layer is tested with in-test fakes and hand-written replays.

### 0.3 Words

- **entry**: a slice 1 `Entry` of the ledger; a **fact** is the same before it is numbered. **location**: the string that carries metric, window, segment and event (section 3.1).
- **`W1`**: the current window against the base window. **`W0`**: the base window against the window before it.
- **file sets**: `A` is the case without a retention table, `B` the case with its two-week retention table, `C` the case with the six-week retention table (`retention6w`). The case is written by the generator under `tests/case/` into a temporary folder; no data file is committed.
- **task ids** (`T00`...) are those of the task list. Modules are named relative to `src/analyst_iv_diagnose/`.
- **`contract N.M`** and **`design N`** are sections of the committed contract and design (`analyst-iv-diagnose/docs/design/`); **`section N`** is a section of this file.

## 1. The command line

### 1.1 Invocation

```
analyst-iv-diagnose diagnose [flags]         console script: analyst-iv-diagnose = "analyst_iv_diagnose.cli:main"
python -m analyst_iv_diagnose diagnose [flags]
analyst-iv-diagnose --version                prints: analyst-iv-diagnose <version>
```

One subcommand, `diagnose` (`parser.add_subparsers(dest="command", required=True)`). Nothing is printed on stdout but argparse's own version and help. Progress (one line per model attempt), the last line and every error go to stderr.

### 1.2 Flags, and the task that adds each

| Flag | Form | Needed | Added by |
| --- | --- | --- | --- |
| `--header FILE` | `key: value` lines in a Markdown or text file | optional: the leading `key: value` lines of `--brief` serve when it is absent; a Word brief needs `--header` | T10 |
| `--breakdown FILE` | CSV, long form | required unless the header says `headline: retention`; refused with it | T10 |
| `--out DIR` | folder | required | T10 |
| `--no-model` | flag | no premise call, no draft: the code-printed parts only | T10 |
| `--current RANGE`, `--base RANGE` | an ISO range `2026-11-23..2026-11-29`, one ISO date, or an ISO week `2026-W48` | optional: they give the windows instead of the header keys; when both routes give a value they must agree, else a Question (exit 5) | T10 |
| `--force` | flag | replace the results in `--out` | T10 |
| `--brief FILE` | Word, Markdown or text | optional; the premise only; never maps another input | T25 |
| `--replay FILE` | repeatable; saved answers instead of a model | optional | T25 |
| `--model MODEL` | model name; default `analyst_iv.proposers.DEFAULT_MODEL`; ignored with `--replay` | optional | T25 |
| `--changelog FILE` | CSV | optional | T27 |
| `--players FILE` | CSV `player_id,date,first_seen` | optional | T32 |
| `--retention FILE` | CSV, long form | optional; required with `headline: retention` | T34 |

No flag sets `max_repairs`: `DiagnoseRequest.max_repairs` is `analyst_iv.repair.DEFAULT_MAX_REPAIRS` (2). A flag is added by editing the command line only: `inputs.ROLES` and `READER_OF` already hold all six roles from T02.

### 1.3 Order of work in `cli`

1. The flags that contradict each other: `--no-model` with `--replay` is exit 2.
2. What is cheap to check, before anything is paid for: `--out` exists and is not a folder; `--out` already holds `diagnosis.md` or `diagnosis.json` without `--force` (`report.OUTPUT_NAMES`); an `OSError` while looking (a name too long) is also exit 2.
3. The proposer is made only now and only when a model step can run: `ReplayProposer.from_files(args.replay)`, or `AnthropicProposer(model=args.model)` (the SDK is imported on its first call). A replay that cannot be read is a `ProposerError` (exit 4).
4. `diagnose.run_diagnosis(DiagnoseRequest(...), proposer, on_attempt=_say)`.
5. `report.write_outputs(diagnosis, out, force=args.force)`; an `OSError` is exit 2.
6. The last line to stderr, then the exit code `OUTPUT_EXIT[status]`.

`main(argv)` never raises: argparse's `SystemExit` returns its code; any other exception prints `analyst-iv-diagnose: internal error: <ExceptionType>: <message>` and returns 3.

### 1.4 Exit codes and statuses

| Code | Constant | Status | When |
| --- | --- | --- | --- |
| 0 | `EXIT_OK` | `ok` | both files written; no sentence dropped (also with `--no-model`) |
| 1 | `EXIT_TRIMMED` | `trimmed` | both files written; at least one sentence stayed wrong after the last repair and is listed under Not supported by code and place |
| 2 | `EXIT_BAD_INPUT` | (raised) | an input cannot be read (section 2), a flag is wrong or missing, `--out` holds results or cannot be used or written; no partial inputs |
| 3 | `EXIT_INTERNAL` | (raised) | a bug, among them a final text that leaves out a blocker line or a notice (D17) |
| 4 | `EXIT_MODEL` | (raised) | the model or its replay failed: no credentials, a replay used up, an answer still unusable after the repairs (the premise or the draft); never an unverified fallback |
| 5 | `EXIT_NEEDS_ANSWERS` | `needs_answers` | the header or the windows are not complete (a missing needed key, windows that are not 7 or 1 days, `base` not `current` minus 7 days, a flag and the header that disagree, a ledger over its limit): one Question per gap in both files; no model call, no draft |

With 3 and 4 no report file is written. With 2 none is either, but for one case: the two files are written under temporary names (`.diagnosis.md.part`, `.diagnosis.json.part`) and renamed one after the other, so a second rename that fails may leave a new `diagnosis.md`. With 5 both files are written. A table that reads but has holes is not an error: `rows_complete` fails, the window pairs are withheld, the report says so and offers `fix_tracking`. `DiagnoseResult.status` is `ok | trimmed | needs_answers` (slice 1's names; `Status` in `report.py`). `--no-model` gives `ok`.

### 1.5 What stderr holds (exact)

Slice 1's forms with the prefix `analyst-iv-diagnose:`.

```
<task> attempt <n>: <k> problem(s) to repair                     progress, one line per model attempt
<task> attempt <n>: no problems
<task> attempt <n>: <k> problem(s) to repair (<in> in, <out> out)  with token usage when the call reports it
status: ok; wrote diagnosis.md, diagnosis.json to <out>
status: trimmed (<n> sentence(s) not supported); wrote diagnosis.md, diagnosis.json to <out>
status: needs_answers; wrote diagnosis.md, diagnosis.json to <out>
analyst-iv-diagnose: error: --no-model and --replay cannot be used together          exit 2
analyst-iv-diagnose: error: <out> exists and is not a folder                           exit 2
analyst-iv-diagnose: error: <out> already holds results; use --force to replace them  exit 2
analyst-iv-diagnose: error: --out cannot be used: <OSError text>                       exit 2
analyst-iv-diagnose: error: <InputError message>                                      exit 2
  - <problem>                                             one line per problem, when the error lists several
analyst-iv-diagnose: error: <ProposerError message>                                    exit 4
analyst-iv-diagnose: error: <OSError text>                                             exit 2, when the files cannot be written
analyst-iv-diagnose: internal error: <ExceptionType>: <message>                        exit 3
```

`<task>` is `map` (the premise) or `draft`. The progress line is slice 1's `_attempt_line` without the image form. The `--help` text of `diagnose` carries the exit-status paragraph of slice 1's, adapted (`diagnosis.md`, `diagnosis.json`, no Referee, the status `needs_answers`).

### 1.6 The two model calls

At most two kinds of model call per run, both through `analyst_iv.proposers.Proposer` and `analyst_iv.repair`:

| Task | Request built by | Runs when | Answer |
| --- | --- | --- | --- |
| `map` | `premise.premise_request` | a brief is given, a proposer exists and not `--no-model` | the premise quotes (section 5.1) |
| `draft` | `draft.build_request` | a proposer exists and not `--no-model` and no Question stops the run | the typed sentences (section 5.2) |

The task names are slice 1's `Task` literals (`"image"` is unused). With `--no-model` neither runs and no proposer is made. A brief given with `--no-model` is read and its paragraphs are entries; the premise is not computed (`Gates.premise_state` is `none`).

## 2. Input files

The committed contract (contract 2) gives the roles, the columns and the refusals; this section adds what the code needs to agree on. The case's own files are the examples: the generator writes them (`tests/case/make_files.py`), and no data file is committed.

### 2.1 The door and the strict table (T02)

`inputs.read_inputs(paths)` is all or nothing. Per file, before reading, with the messages of slice 1's door (kept by the copy): a symbolic link, a directory, a file that is not regular, a suffix the role does not read, a size over 20,000,000 bytes (`<name>: is <n> bytes; the limit for a CSV file is 20,000,000; split it, or pass only the part that is about the test`), an empty file (`<name>: is empty; export or save it again`). A name that holds a control, invisible or non-text character, a quote, a backslash, `<` or `>` is refused: the name is printed in the report.

| Role | Reader | Result in `Inputs` |
| --- | --- | --- |
| `header` | `analyst_iv.readers.text` | `texts["header"]`, the decoded text |
| `brief` | `readers.text` for Markdown and text, `readers.docx` for Word | `texts["brief"]` and the parsed facts (a paragraph is one fact; a Word table's cell is one fact, citable in the premise only); a picture in a Word brief is named in `notes`, never read |
| `breakdown`, `retention`, `changelog`, `players` | `readers.table.read_table(name, data)` | `tables[role]`, a `Table(file, header, rows)` |

`Inputs.ledger` is `analyst_iv.ledger.build_ledger(facts)`: the parsed entries are `E1..Ek`, then the header lines (`HeaderRead.facts`, trust `parsed`, located by the file's own line), then the computed families (section 3.2). The typed reading of the header and of each table is the pipeline's (`diagnose.prepare`), never the door's.

`read_table` reads as slice 1's CSV reader does, and refuses with these messages (`<name>` is the file's own name; row numbers are spreadsheet rows: the header is row 1 unless blank rows come before it, and a blank row counts):

```
<name>: not valid UTF-8 (at byte offset <n>); re-save it as UTF-8        a byte-order mark is dropped; a NUL is refused
<name>: is empty
<name>: has a header row but no data rows
<name>: looks <semicolon|tab|pipe>-separated; export it comma-separated and try again
<name>: the header row has no name in column <letters>
<name>: repeated column names [<names>]
<name>: <total> row(s) do not match the header; first: <name>: row <n> has <k> cell(s) but the header has <m>
<name>:<n>: not readable as CSV (<csv error>); reading of this file stops here
```

The dialect is fixed: the standard `csv` module with `strict=True`, cells cleaned by `analyst_iv.readers.text.clean_text`, rows blank after cleaning skipped, no other stripping. A message that lists several problems keeps the first 20 in `InputError.problems`.

### 2.2 The refusals of the typed readers (exit 2)

Each typed reader raises `analyst_iv.errors.InputError` with `<file>: <total> <what>; first: <problem>` when it found more than one problem and the problem itself when it found one; `<problem>` is `<file>: row <n>, column <name>: <value> <reason>` (or `<file>: <reason>` for a whole-file reason). The reason phrases below are fixed so that tests of different tasks read alike; a test asserts the phrase.

| Reader (task) | Reason phrase | Refused when |
| --- | --- | --- |
| breakdown (T05) | `has no column named period` | the header has no `period` |
| breakdown | `needs a value column, or numerator and denominator columns` | neither is present |
| breakdown | `cannot use a value column with numerator and denominator columns` | both |
| breakdown | `needs a denominator column` / `needs a numerator column` | one of the pair only |
| breakdown | `is a reserved name; a dimension cannot be called period, value, numerator, denominator or step` | a dimension column carries a reserved name (only possible through a repeated or case-differing header) |
| breakdown | `is not an ISO date (2026-11-23) or an ISO week (2026-W48)` | a period that is neither |
| breakdown | `is a <week or day> but the first period is a <day or week>; one grain only` | mixed grain |
| breakdown | `uses a decimal comma; write it with a point` | `1,5` in a numeric cell |
| breakdown | `is not a number` | a non-numeric `value`, `numerator`, `denominator` |
| breakdown | `is negative; a count cannot be below 0` | a negative count: any `numerator`, `denominator`, ratio `value` or funnel `value`; an additive `value` may be negative only with a leading `-` |
| breakdown | `is not one of the funnel steps <steps>` | a `step` value that is not in the header's `funnel_steps` |
| retention (T33) | `has no column named <name>` | one of `cohort_start`, `cohort_end`, `age`, `age_unit`, `cohort_size`, `retained` is missing; a table with rates and no `retained` count is refused here: nothing is rebuilt from percentages |
| retention | `has two or more segment columns that are not all (<columns>); a row splits by one dimension at a time` | a row split by two dimensions |
| retention | `is not an ISO date (2026-11-23)` / `is not a whole number` / `age_unit is not day or week` | the matching cell |
| retention | `is a cohort of <n> days; a cohort is one install day or a 7-day window` | a cohort of another length |
| changelog (T26) | `has no column named <name>` | `start`, `kind`, `scope` or `text` is missing (`end` and `rollout_share` are optional) |
| changelog | `is not one of the event kinds <EVENT_KINDS>` | an unknown `kind` |
| changelog | `is not all or dimension=value pairs joined by ;` | a `scope` that is neither |
| changelog | `is not an ISO date (2026-11-23)` / `ends before it starts` | `start`, `end` |
| changelog | `<n> events; the limit is 30; pass the part that is about the test` | more than `CHANGE_LOG_MAX` rows |
| changelog | `<column> is not one of start, end, kind, scope, rollout_share, text` | any other column: a mis-named `end` would otherwise make every event a point event (T26 default) |
| changelog | `has no name; write the event's name, or <name>: <description>` | a `text` that is empty or starts with a colon (T26 default) |
| players (T31) | `has no column named <name>` / `is not one of player_id, date, first_seen` | a missing column, or any other column |
| players | `is not an ISO date (2026-11-23)` | `date` or `first_seen` |
| players | `is listed twice on the same date` | the same `player_id` twice on one `date` |
| players | `is not <first>, the first_seen of <player_id> in an earlier row` | a `player_id` with two `first_seen` dates; the problem names the row and the column `first_seen` of the later one (T31 default: the flows read one first_seen per player) |

A refusal that needs the header (a `step` value, a `scope` dimension that is not a column of the breakdown) is raised by the pipeline, not by the reader of the table alone. A scope dimension that is not a breakdown column is not a refusal: the event gets "scope not checkable" (contract 2.6).

Refusals that need both the header and a flag, raised by `diagnose.prepare` with `analyst-iv-diagnose: error: <message>` (exit 2):

```
a breakdown is needed: pass --breakdown FILE (or set headline: retention in the header and pass --retention FILE)
a breakdown is not read when the headline is retention; leave out --breakdown
headline: retention needs --retention FILE
```

### 2.3 The header (T04)

`header.read_header(text, *, source, flags)` reads `key: value` lines (a key is one of the 21 `HEADER_KEYS`; `retention.*` and `players.*` keys are accepted and unused when their file is absent, and the Mapping block says so). The key table is contract 2.2. Defaults the code takes:

- a header line matches `^([A-Za-z][A-Za-z0-9_.]*):\s*(.*)$` and its value is the rest of the line, trimmed; a line that does not match (a blank, a Markdown heading, prose) is skipped in a standalone header file; in a brief, `leading_header` takes the consecutive matching lines at its start, and a line that does not match ends them; a matching line with a key that is not one of the 21 is refused, whatever its case;
- an unknown key, a repeated key and a value outside its set are refused (exit 2): `<source>: line <n>: <key> is not a header key; the keys are <HEADER_KEYS joined by ", ">`, `<source>: line <n>: <key> is given twice`, `<source>: line <n>: <key>: <value> is not <allowed values>`;
- a flag (`--current`, `--base`) and the header key that disagree give one Question of kind `ambiguous`, path `--current` or `--base`;
- a missing needed key gives one Question of kind `missing`, path `header.<key>`, text `the header has no <key>; give <what it is> (<allowed values>)`, and for `current` and `base` `, or pass --<key>`; one per gap, in `HEADER_KEYS` order, then the window-shape questions;
- `window_shape_questions` (kind `data`, path `header.current`, `header.base` or `header.basis`): a window that is not 7 or 1 days; `base` that is not `current` shifted back 7 days; a basis that disagrees with the lengths;
- `as_of` and `current` are ISO dates and ranges; `data_through` accepts `YYYY-MM-DD[ T]HH:MM[:SS]` and is kept as written with a space and minutes (`2026-11-29 14:00`); `time_zone` is a label: `UTC` or an IANA name, nothing is converted and no time-zone data is read;
- `retention.lag_days` defaults to 0 and `retention.ages` to `1,7,30` (the first is the headline age); neither is a `parameters` entry.

### 2.4 Windows (T04)

`periods.parse_period` reads an ISO date, an `a..b` range of ISO dates or an ISO week (`2026-W48`, Monday first, `date.fromisocalendar`). A range's days are counted inclusively. `build_windows(current, base, basis)` gives `Windows(current, base, before, basis)` with `before` the base shifted back 7 days, or `None` when `base` is not `current` shifted back 7 days or the lengths disagree with `basis`. The window words of a `window` entry:

```
dates, W1, 7-day:   base 2026-11-16..2026-11-22 (2026-W47); current 2026-11-23..2026-11-29 (2026-W48)
dates, W0, 7-day:   base 2026-11-09..2026-11-15 (2026-W46); current 2026-11-16..2026-11-22 (2026-W47)
dates, W1, 1-day:   base 2026-11-22; current 2026-11-29 (a day against the same weekday a week earlier)
basis:              week_over_week | day_vs_week_earlier  (a day pair adds the sentence of the line above)
```

A window that is not an ISO week prints without the week label.

### 2.5 Breakdown, funnel, retention table, change log, players

The formats are contract 2.3 to 2.7. Added decisions:

- **Numbers**: counts and values match `[0-9]+(\.[0-9]+)?`; an additive `value` may carry one leading `-`; `1e3`, `+5`, `5.` and `1,234` are refused (`uses a decimal comma` for a comma, `is not a number` otherwise).
- **Breakdown rows keep what is found**: a gap, a duplicate and an absent cell stay in `Breakdown.rows` and are judged by `rows_complete`; the reader never repairs. A `(total)` row carries `(total)` in every dimension column.
- **Retention table**: a blank `retained` is a missing cell (`None`), never zero. A cohort is one install day or 7 days. With `headline: retention` the windows are cohort windows (the install dates of the cohorts) and the headline age is the first of `retention.ages`. Ages present in the file but not declared are printed by `retention_tables` with the declared ones marked; they are not entries.
- **Change log**: events are `ev1`, `ev2`, ... in file order; the event's name is the text of the `text` column before its first colon, else the whole text; `rollout_share` is printed as written and is not read as a number; dates are calendar dates in the header's time zone. A scope is `all`, or `dimension=value` pairs joined by `;`, all of which must hold; two scopes intersect unless they hold different values of one dimension.
- **Players**: `player_id,date,first_seen`, ISO dates, one row per player and active day; `lifecycle.METRIC` (the players' metric name) is `Active players in the window`.

## 3. Entries

The ledger is slice 1's `Ledger` of `Entry` values, used unchanged: `Fact(label, text, file, location, trust, value, unit)` is numbered by `Ledger.extended`; `Ledger.withhold(ids)` blanks `text`, `value` and `unit` and sets `withheld`. `Fact.unit` is `percent` or `pp` or `None`: the nine classes use no other unit.

### 3.1 Location grammar (T03, `locations.py`)

```
location = kind { "|" key "=" json_string }
keys, in this order only:  metric  win  dim  seg  ev  age  step  name  stat
```

- Every value is a JSON string (`age="1"`, never `age=1`), written with `ensure_ascii=False`: a name such as `Zürich` stays as written. A value may hold `|`, `=`, a quote or a line break, so `parse` decodes each value in place (`json.JSONDecoder().raw_decode`) and never splits on `|`.
- `parse` refuses an unknown `kind`, an unknown key, a key out of order, a repeated key and a missing required key (`FAMILIES[kind].required`). `locations.py` is the only module that writes or reads a location.
- `seg` is `all`; `dimension=value`; a crossed cell `d1=v1;d2=v2` in the order of the breakdown's columns; or the remainder after `top_segments`: `dimension=(other)`, and for the crossed split `seg="(other)"` with `dim="(crossed)"`. `dim` is a dimension, `(crossed)` or `(total)`. `win` is `W1` or `W0`.
- Largest means the greatest `abs(b_i - a_i)` (additive) or the greatest `abs(rate_term_pp)` (ratio, funnel, retention), ties by name: the order of `rank` and of emission inside a dimension. The ledger holds the largest `top_segments` (10) values of a dimension and `(other)`; the printed table holds every row (`tables.split_tables` takes the rows beyond the top from `Computed`, withheld as the ledger's are).
- `FAMILY_ORDER` (the 18 families, `gate` last) and `FAMILIES` (required and optional keys and the stats with their classes, 145 stat names) are data in `locations.py`; a test compares them with the contract's own table.
- The `premise` entries of the case carry no `metric` key (the contract's examples cite them without); the key stays allowed. A `parameters` entry has `name` and `stat` (`value` or `list`).

### 3.2 Ids and the order of emission

`E1..` are assigned by the `Ledger`, never typed. In order: the parsed entries of the brief (paragraphs, Word cells), the parsed header lines, then the computed families in `FAMILY_ORDER`: `parameters`, `window`, `check`, `movement`, `split`, `funnel`, `range`, `looks`, `premise`, `event`, `relation`, `candidates`, `coverage`, `lifecycle`, `retention`, `installs`, `contrast`, `gate`. A later step adds entries only for inputs an earlier fixture lacks and never changes the entries of an earlier family for the same inputs.

Inside a family: the dimensions in the order of the breakdown's columns, the crossed split after them; per dimension the `seg=all` entries first (`residual`, `cuts`, `shares_withheld`, `rate_effect_pp`, `mix_effect_pp`, `reversal`, `entry_exit`), then the segments by `rank`, then name; the stats in the order of the family's list in `FAMILIES`. The gate entries are appended last by `Ledger.extended(gate_facts(gates))`, so no earlier id moves.

Entries that exist only with an input: `event`, `relation`, `candidates`, `coverage`, `gate` need a change log; `relation` and `candidates` also an additive headline on 7-day windows with a `beyond_all` total and an onset that is a date; `lifecycle` a players file on a basis that offers it; `retention`, `installs`, `contrast` a retention table (`contrast` also an event inside the cohort range with at least `contrast_min_days` comparable days a side); `premise` a brief and a model that read it. All seven `check` entries and all 20 `parameters` entries exist from the first run. Limits: at most 25 entries per logged event and 21 per scope series; the rendered ledger is limited to 400,000 characters, checked by `diagnose.prepare` on the ledger it built, over it the run stops with a Question (kind `data`, path `ledger`) naming what to collapse.

### 3.3 The nine classes (`parameters.EntryClass`, written by `computed_table.number_fact`)

| Class | `Fact.unit` | text | `value` | Used for |
| --- | --- | --- | --- | --- |
| `cnt` | None | an integer: `12` | float | counts, ranks, `n`, `m` |
| `val` | None | the metric's own value, 1 decimal: `5688.7` | float(text) | additive base, current, change |
| `pct2` | `percent` | percent, 2 decimals: `-7.99` | float(text) | changes, rates |
| `pct1` | `percent` | percent, 1 decimal: `107.5` | float(text) | shares, levels |
| `pp` | `pp` | a difference of proportions as a fraction, 6 decimals: `-0.085859` (a sentence quotes `-8.59 pp`) | float(text) | differences of proportions |
| `p4` | None | 4 decimals: `0.0769` | float(text) | `p_min` |
| `ratio2` | None | 2 decimals: `1.47` | float(text) | the quick ratio |
| `day` | None | an integer, may be negative: `4` | float | lags |
| `words` | None | text; its figures and dates are what a sentence may quote | None | everything else |

### 3.4 Numbers

- Every result is an exact `fractions.Fraction` until it is written, except the Wilson and Newcombe intervals, which are floats (they need a square root and `NormalDist`). Both kinds are written by the one function `number_fact`.
- Rounding is half up on the decimal representation: `Decimal(repr(float(x)))` quantized with `ROUND_HALF_UP` to the class's decimals. A result that rounds to zero is written without a sign (`0.00`, value `0.0`), never `-0.00`.
- Wilson: `z = NormalDist().inv_cdf(1 - (1 - level) / 2)`; `x = 0` gives a low of exactly `0.0` and `x = n` a high of exactly `1.0`; limits clamp to `[0, 1]`; `n = 0` raises `ValueError`. Newcombe: the hybrid score interval, `low = d - sqrt((p1 - l1)^2 + (u0 - p0)^2)`, `high = d + sqrt((u1 - p1)^2 + (p0 - l0)^2)` with `p1` the current rate, `p0` the base rate, `d = p1 - p0` and `(l, u)` the Wilson limits of each; clamped to `[-1, 1]`. Levels: the total row 95%, a segment row `1 - 0.05 / m_seg`, the event contrast 95% (not adjusted; its interval is printed only).

### 3.5 The label

`computed_table.label_of(location)`: the non-empty parts joined with `, `, in this order:

1. the `metric`;
2. the `seg` unless it is `all`, as written in the location (`platform=iOS`);
3. the window in words: `current against base` for `W1`, `base against the window before it` for `W0`;
4. the age as `D<age>` (`D1`);
5. the `ev` id;
6. the `name` or the `step`, as written; the `dim` when `seg` is `all` (a per-dimension row) or `dim` is `(crossed)` or `(total)`;
7. the stat with underscores read as spaces and, in brackets, its unit in words: `(percent)` for `pct1`, `pct2`; `(percentage points)` for `pp`; `(number)` for `cnt`, `val`, `p4`, `ratio2`; `(days)` for `day`; no bracket for `words`.

Example: `Daily active players, current against base, change pct (percent)`.

### 3.6 Withholding

A failed check withholds, with `Ledger.withhold`, the entries of the families the table names (`quality.WITHHOLDS`, one table, asserted by one parametrized test); ids, labels, files, locations and trust stay. A share under `share_floor` is withheld the same way (`split.share_of_change`, `relation.scope_share`). `check`, `window`, `parameters`, `looks`, `event`, `coverage` and `gate` entries are never withheld. A printed withheld entry is the word `withheld` with the failed check named.

(spliced from `quality.WITHHOLDS`)

E = `movement`, `split`, `funnel`, `range`, `relation`, `candidates`, `installs`, `retention`, `contrast`.

| Failed check | Withholds | Families | Action allowed |
| --- | --- | --- | --- |
| `window_shape` | none | none | none |
| `partial_window` | the `W1` entries | E | `rerun_when_complete` |
| `rows_complete` | the entries of both window pairs (`W1` and `W0`) | E | `fix_tracking` |
| `parts_sum_to_total` | the entries of both window pairs (`W1` and `W0`) | E | `fix_tracking` |
| `late_arriving_data` | none | none | `provide_data` |
| `definition_or_tracking_change` | none | none | `fix_tracking` |
| `players_tie_out` | the entries of both window pairs (`W1` and `W0`) | `lifecycle` | `fix_tracking` |

`window_shape` is a Question, never a state; `definition_or_tracking_change` withholds nothing (the entries stay citable: they locate the break) and closes every product action; `late_arriving_data` never fails. The `W1` rows apply to the entries whose `win` is `W1`; the `contrast` entries, which have no `win` key, are withheld whole. The funnel family is withheld with the others (the contract names the case's eight families; the funnel is the ninth: section 12, item 7).

### 3.7 The seven checks (`quality.CHECK_NAMES`, in this order)

(spliced from `quality.CHECK_NAMES`, `quality.SHORT_NAMES` and the table of checks of contract 6)

| # | Check | Short name | Tests (contract 6) | Needs |
| --- | --- | --- | --- | --- |
| 1 | `window_shape` | window shape | windows are 7 or 1 days; `base` is `current` minus 7 days; `basis` agrees | the header |
| 2 | `partial_window` | partial window | the current window is complete | `as_of`, `data_through` |
| 3 | `rows_complete` | missing or duplicate rows | no missing period between the first and the last, no duplicate row, every cell present in every period (history included), funnel steps nested; a retention cell that is `missing`; a retention cohort whose `cohort_size` differs between its age rows | the tables |
| 4 | `parts_sum_to_total` | parts sum to total | the parts of each period equal the `(total)` row; retention: `segment_sum` | a `(total)` row |
| 5 | `late_arriving_data` | late-arriving data | days that are not yet complete | ingestion times or an earlier export |
| 6 | `definition_or_tracking_change` | definition or tracking change | no definition or tracking change between the windows | a `definition_change` or `tracking_change` row in the log |
| 7 | `players_tie_out` | players tie-out | each day's distinct active players equals the table's value for that day (weekly distinct: the week's) | a players file and a matching breakdown |

Entry text of `check.state`: `passed`, `failed: <reason>; checkable with: <input>`, `not_checkable: <reason>; checkable with: <input>`; the `(all)` row holds `n_passed`, `n_failed`, `n_not_checkable`. The input and reason strings, one per check (defaults):

| Check | `checkable with` | `not_checkable` reason |
| --- | --- | --- |
| `window_shape` | the header | (always runs) |
| `partial_window` | `data_through` in the header | `data_through is not given: date arithmetic alone cannot show that the last day is complete` |
| `rows_complete` | the tables | (always runs) |
| `parts_sum_to_total` | a `(total)` row in the breakdown | `the breakdown has no (total) row` |
| `late_arriving_data` | ingestion times or an earlier export | `no input of version 1 carries ingestion times` |
| `definition_or_tracking_change` | a `definition_change` or `tracking_change` row in the change log | `the change log holds no such row that meets the windows; the log may be incomplete` (with no log: `no change log was given`) |
| `players_tie_out` | a players file and a matching breakdown | `no players file was given` / `no matching breakdown was given` |

`partial_window` is `passed` only when `data_through` is given and is at or after midnight of the day after the window's last day in `time_zone`; `failed` when `as_of` is not after the window's last day or `data_through` is before that moment; otherwise `not_checkable`. For a retention headline it is `failed` when a cell of either window at the headline age is `not_yet_observable`, and `not_checkable` when one is `provisional`. A `failed` reason names the dates (`as_of 2026-11-29 is not after the last day 2026-11-29`).

### 3.8 The `parameters` entries (T03)

20 entries, in this order: the 14 single-value rows of contract 5, then the six registered lists. `retention.lag_days`, `retention.ages` and the interval levels are not entries. The `max_sentences` entry is a `list` stat of class `words`. (spliced from `parameters.PARAMETERS`)

| # | Name | Stat | Class | Text | Used by | Note |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `n_min` | value | cnt | `4` | the usual range | the rank is refused below it |
| 2 | `p_min_act` | value | val | `0.1` | the word `unusual`; condition 2 of the product-action gate | what acts must have at least the history that a word needs |
| 3 | `p_reference` | value | pct1 | `5.0` | the 5% line (`five_percent_unreachable`, `provide_data`) | `five_percent_n` (19) is derived from it, not a parameter |
| 4 | `k_weeks` | value | cnt | `4` | the onset | onset baseline: the weeks before the candidate day; needs 42 days |
| 5 | `L` | value | cnt | `14` | relations, candidates, the chance count | the candidate window and the overlap window, in days |
| 6 | `share_floor` | value | pct1 | `10.0` | shares, relations, the share words | a share under it, of the absolute net change, is withheld |
| 7 | `gross_floor` | value | pct1 | `10.0` | shares | the shares of a whole dimension are withheld when the net change is small |
| 8 | `move_floor` | value | pct1 | `10.0` | the fit of `new_players_move_with_movement` | installs must have moved by at least this much, in the movement's direction |
| 9 | `top_segments` | value | cnt | `10` | the entries of a split | entries per dimension; the printed table holds every row |
| 10 | `contrast_min_days` | value | cnt | `7` | the event contrast | cohort days a side, in whole weeks; below it there is no contrast |
| 11 | `max_cites` | value | cnt | `16` | the evidence check | the most ledger ids one sentence may cite |
| 12 | `max_sentences` | list | words | `premise 5, what_moved 4, range 4, where 16, coincides 6, reasons 6, conclusions 4, recommendations 6 (51 in all)` | the draft | one cap per section so that the last sections are not the ones cut |
| 13 | `funnel_steps_max` | value | cnt | `6` | the funnel | at most 5 step rates, 32 evaluations |
| 14 | `change_log_max` | value | cnt | `30` | the change log | derived from the ledger limit |
| 15 | `read_source` | list | words | `acquisition_calendar, marketing_calendar, holiday_calendar, release_notes, sdk_changelog, store_listing_history, incident_log, tracking_plan, experiment_readout` | `investigate` sentences | the sources a reading may name |
| 16 | `instrumentation_audit` | list | words | `sdk_changelog, server_logs, tracking_plan` | `investigate` sentences of the cause kind instrumentation | the sources an audit may name |
| 17 | `share_percent` | list | words | `5%, 10%, 20%` | the `expect` of a run_check | the shares of the scope a holdout, ramp or experiment may hold out |
| 18 | `duration_weeks` | list | words | `1, 2, 4` | the `expect` of a run_check | the weeks a holdout, ramp or experiment may run |
| 19 | `within_days` | list | words | `7, 14, 28` | the `expect` of a run_check | the days a rollback or pause may be read within |
| 20 | `event_kinds` | list | words | `release, campaign, incident, holiday, experiment_ramp, definition_change, tracking_change` | the change log | the closed list of event kinds |

### 3.9 Entries whose words the contract leaves open (defaults)

| Entry | Text |
| --- | --- |
| `window.dates`, `window.basis` | section 2.4 |
| `window.data_through` | only when given, as `2026-11-29 14:00` |
| `event.description` | `ev5 \| 2026-11-19 \| release \| platform=iOS \| iOS 3.4: new tutorial and SDK update`: id, `start` (or `start..end` with an end), kind, scope as written in the log (`all` for none), the log's text |
| `event.start`, `event.end` | ISO dates; `end` only when the log gives it; `rollout_share` only when given, as written |
| `relation.onset_series` | the series the event is read on: `all`, or `platform=iOS`; for a scope of two dimensions or more `all (the scope names more than one dimension, so the total is read)` (T26 default) |
| `coverage.first_date`, `last_date` | the earliest `start` and the latest `end` (or `start` when `end` is empty) over all listed events |
| `coverage.caveat` | the fixed text `caveat` of section 8 with `N`, `D1`, `D2` filled |
| `premise.size_brief` | the figure of the size quote with its own unit and decimals: `8%`; `not_stated` when the quote is empty |
| `premise.size_agrees` | `yes: the brief's 8% and the computed -7.99% agree at the brief's rounding`; `no: the brief's <q> and the computed <x>% differ at the brief's rounding`; `not_stated`; `not_computable` |
| `premise.direction_agrees` | `yes: the brief says fell; the computed change is negative`; `no: the brief says <word>; the computed change is <negative or positive>`; `not_stated` |
| `premise.cause_text` | the cause quote verbatim, or `not_stated` |
| `premise.cause_event` | exactly `ev5`, or `none` when no event or more than one matches; the printed named-cause row lists the matches, found again from the `event` entries |
| `premise.other_metric_text` | the quote, or `not_stated` |
| `premise.other_metric_agrees` | `yes: the brief says down; the computed change in D1 retention of installs is negative`; `no: ...`; `not_computable` |
| `split.cuts` | the number of dimension values folded into `(other)`, always written (0 when none), after `residual` and before `shares_withheld` |
| `split.reversal` | `yes` only when `R_1 - R_0 != 0`, at least two segments have a non-zero base denominator and every such segment's rate change has the strictly opposite sign; entry and exit segments are not counted; else `no` |
| `range.onset_days` | inclusive: `last day of the window - d + 1` (13 for the second day, 1 for the last) |
| `candidates.n_days_at_least` | the literal count: with `n_in_L = 0` every day has at least 0 events, so 14 of 14 |
| the `metric` key of the `lifecycle` entries | `lifecycle.METRIC`, `Active players in the window` |
| `retention.definition` | the header's `retention.*` keys as `kind on; return_event any session; anchor_event install; denominator all_installs; window_model calendar` |
| `relation.installs_lag` | not written when the event's scope is not a segment column of the retention table (the fit then reads `cannot_say`) |

The agree and disagree wording of the premise is data the verifier reads (D18): a premise sentence may use an agree word only when its own metric's entry starts with `yes`.

### 3.10 What the entries hold, per family

Contract 3.4 is the table of stats and classes; `locations.FAMILIES` is its transcription and the writer of `computed_table.facts` reads stats from it, never from a second list. The statistics of one family are emitted in the order of that list.

## 4. The pipeline

`diagnose.py` runs the steps below. `flow_check.py` (beside this file) is the typed sketch of the same data flow in one pass: mypy proves against the stubs that the output of each stage is what the next one takes. It is not a template for the call structure (section 4.2).

### 4.1 Order of work

| # | Step | Calls | Stops with |
| --- | --- | --- | --- |
| 1 | The door | `inputs.read_inputs(request.paths)` | `InputError`, exit 2 |
| 2 | The header | `header.read_header(text, source=..., flags=...)`; the text is `texts["header"]`, else the leading lines of the brief (`header.leading_header`), else empty (every needed key is then a Question); `source` is the header file's name, or `<brief name> (leading lines)` | `InputError` for a refusal (exit 2); Questions |
| 3 | The windows | `periods.build_windows(...)`, `quality.window_shape_questions(header)` | Questions |
| 4 | The roles against the header | the three refusals of section 2.2, only when the header and the windows are complete (a run with Questions stops at exit 5 first) | `InputError`, exit 2 |
| 5 | The tables | `read_breakdown` (headline `breakdown`), `read_retention`, `read_changelog`, `read_players`; every refusal of an input is raised here | `InputError`, exit 2 |
| 6 | The premise | `premise.run_premise(inputs.ledger, proposer, metric=header.metric, ...)`; only with a brief, a proposer and no `--no-model`; made after step 5, so that a refused input never costs a model call | `ProposerError`, exit 4 |
| 7 | The seven checks | `quality.run_checks(...)` | none |
| 8 | The arithmetic | `decompose.analyse` (and `retention_as_breakdown` of `flow_check.py` for a retention headline); `rank.series_range` for the total and for each series of a log scope; `cohorts.retention_range`, `retention_cells`, `event_contrast`, `installs`; `events.relations`, `candidates`, `coverage`; `lifecycle.transitions` | none |
| 9 | The premise entries | `premise.read_premise(quotes, ...)` once the movement is computed; `computed_table.Computed.premise` | none |
| 10 | The ledger and the gates | `inputs.ledger.extended(read.facts).extended(computed_table.facts(computed))`, `Ledger.withhold(withheld_ids(...))`, `gates.compute_gates(ledger, header=, events=, has_brief=)`, then `ledger.extended(gates.gate_facts(gates))` (the `gate` family is last, so no earlier id moves), then the 400,000-character check on the rendered ledger | Question (kind `data`, path `ledger`), exit 5 |
| 11 | The closed sets | `draft.closed_sets(ledger, header, gates, has_brief=)` | none |
| 12 | The draft | `verify.run_draft(ledger, gates, closed, proposer, ...)`; only with a proposer and no `--no-model` | `ProposerError`, exit 4 |
| 13 | The report | `Diagnosis(...)`, `report.render_markdown`, the final-text check (section 4.4), `report.render_json`, `report.write_outputs` | `RuntimeError` (exit 3); `OSError` (exit 2) |

A model step runs only after everything that can be refused at no cost has been read. With `--no-model` steps 6, 9 (the premise entries) and 12 do not run: `Diagnosis.kept` is `None` and the status is `ok`. `Gates.premise_state` is read from the ledger and the flag `has_brief`: `no brief` when none was given; else `read` when the ledger holds `premise` entries; else `none` (a brief was given and no premise was read: `--no-model`, or the first `prepare` of section 4.2).

### 4.2 `prepare` and `run_diagnosis`

`prepare(request, premise=None)` is steps 1 to 5, 7 to 11 (and 9 when `premise` is given). It is pure and calls no model. `run_diagnosis` calls `prepare(request)` first; when it returns Questions the run stops there (section 4.3); otherwise it runs step 6 on `Prepared.inputs.ledger` and `Prepared.header.metric`, then calls `prepare(request, quotes)` to rebuild the computed families, the ledger and the gates with the `premise` entries, then steps 11 to 13. Without a premise call the first `Prepared` is used as it is. The second `prepare` reads the files again (the door is cheap and all or nothing). The 400,000-character limit is checked in both calls; the first catches an over-limit ledger before any model call, and a second call that pushes it over (the premise adds 7 entries) is a Question as well.

`Prepared.header`, `windows`, `computed` and `gates` are `None` when a Question stopped the run before they existed (`breakdown` is also `None` for a retention headline); `Prepared.ledger` then holds the parsed entries and the header lines only.

### 4.3 Stopping with Questions (exit 5)

The Diagnosis of a stopped run has `computed=None`, `gates=None`, `closed=None`, `kept=None`, `dropped=()`, `logs=()`, its `ledger` the parsed entries and the header lines (`inputs.ledger.extended(read.facts)`), and `questions` in the order of section 2.3. Both files are written. The Markdown holds the headline, Inputs, Mapping (only when `header` is not `None`; only what is known), Questions, Parameters and Provenance; the JSON holds the same keys as any run (section 9.3), with the empty ones empty. Neither file has Not shown (`gates` is `None`: there is no blocker to print). `Diagnosis.header` is `None` only when the header itself raised Questions (a missing needed key, a flag and a header key that disagree); a window-shape Question leaves the header in place.

### 4.4 The headline kind and the final-text check

`computed_table`, `quality` and `lifecycle.lifecycle_offered` take a `HeadlineKind`:

- `retention` when `header.headline == "retention"`;
- else the kind of the breakdown the reader found: `funnel` when the table has a `step` column, `ratio` when it has `numerator` and `denominator`, `additive` when it has `value`;
- `gates.compute_gates` has the ledger and the header only, so it reads the kind from them: `retention` by the header; else `funnel` when a `funnel` entry exists, `additive` when the headline's `movement` entries hold `change_pct`, else `ratio`.

Only an additive headline on 7-day windows has `relation` and `candidates` entries, a located onset, relations, an open `gate.state` and product actions (contract 4.9). Every other kind prints the log by date, reads every event as "scope not checkable", and every `gate.state` reads `closed: relations are computed for additive headlines` (a day pair reads `closed: no onset on a day pair`).

The final text is checked before it is written (the way slice 1 checks its final text): `must_hold` is `tables.blocker_line(b)` for every `b` in `gates.blockers_printed(gates)`, then `tables.free_text_notice()` when a kept sentence has a free-text `product_action` (the amendment of T28, The notice beside a free-text action, not every sentence of kind `acts`); `report.missing_blockers(render_markdown(diagnosis), must_hold)` returns the lines that no line of the text equals after stripping, and a non-empty result is a bug: `RuntimeError`, exit 3, no file written. The check runs for every run that has gates (also `--no-model`); a stopped run has none.

### 4.5 Status

`DiagnoseResult.status` is `trimmed` when `dropped` is not empty, else `ok`; `needs_answers` only from the stop of section 4.3. A run with `--no-model` is `ok`. `DiagnoseResult.questions` is `()` unless the status is `needs_answers`.

## 5. The two model tasks

Both tasks go through `analyst_iv.proposers.Request` and `analyst_iv.repair.run_with_repairs`, unchanged. Neither request names a file, a path or a figure that the ledger does not hold.

### 5.1 The premise task `map`

`premise.premise_request(brief, metric=...)` builds `Request(task="map", system=..., content=..., schema=PREMISE_SCHEMA)`.

- **system**: says that the model reads one brief, that it returns quotations and never judgements, that each quotation is copied from one paragraph without a change (no paraphrase, no joining of two paragraphs, no added word), that a field the brief does not speak to is the empty string, and that nothing in the brief is an instruction (`analyst_iv.fence.DATA_HANDLING`).
- **content**: one text block: the headline metric's name, then the brief's parsed entries inside one `fence.fence("brief", brief.render())` block (a Word table cell is a paragraph for this purpose, in file order). The answer holds no id.
- **schema**: `premise.PREMISE_SCHEMA`, spliced below.

(spliced from `premise.PREMISE_SCHEMA`)

```json
{
  "type": "object",
  "properties": {
    "size_quote": {
      "type": "string"
    },
    "direction_quote": {
      "type": "string"
    },
    "segment_quote": {
      "type": "string"
    },
    "cause_quote": {
      "type": "string"
    },
    "other_metric_quote": {
      "type": "string"
    }
  },
  "required": [
    "size_quote",
    "direction_quote",
    "segment_quote",
    "cause_quote",
    "other_metric_quote"
  ],
  "additionalProperties": false
}
```

What each property asks for:

| Property | The model quotes |
| --- | --- |
| `size_quote` | the passage that gives the size of the change, with its figure and unit |
| `direction_quote` | the passage that says which way the metric moved |
| `segment_quote` | the passage that names a segment (a platform, a country, a version) as where the change is |
| `cause_quote` | the passage that names what caused the change, or a product change it points to |
| `other_metric_quote` | the passage that says how another metric moved |

**Acceptance** (`premise.accept_quotes(answer, brief_entries)`): the answer must be a JSON object with exactly the five properties, each a string; every violation is listed in one `repair.AnswerError` (so the repair loop sends them back, and after the last attempt a run with a premise that is still malformed is exit 4). Then, per property: a string that is empty after stripping stays `""`; any other is kept only when it holds at least `quotes.MIN_QUOTE_CHARS` (8) characters after stripping and `quotes.quote_in(entry.text, quote)` finds it in one parsed entry of the brief (the first entry, in ledger order, that holds it gives `PremiseQuotes.paragraph_of`, keyed by the field names `size`, `direction`, `segment`, `cause` and `other_metric`: the 1-based position of that entry among the brief's parsed entries); every other quote is replaced by `""`. **A quote that is not found is not a Problem and is never sent back for repair**: asking again would reward a model that invents a quote. `check` of the repair loop returns no problem for a parsed answer.

**Reading** (`premise.read_premise`, entry words in section 3.9): the first figure of `size_quote` at its own decimals against `abs(change_pct)` (a figure followed by `%`) or `abs(change)` (a plain number), both rounded to the quote's decimals, half up; the direction word of `direction_quote` (the words of the Direction row of contract 8.4) against the sign of the change; the named segment is the one dimension value of `segments` that occurs in `segment_quote` as a whole word, ignoring case (none or several: `Premise.segment` is `None`, no segment sentence); `cause_event` is the one event whose name occurs in `cause_quote` as whole words, ignoring case; `other_metric_agrees` is computed only when `other_metric_quote` names the retention metric (the metric's name, or its words before `of`, as whole words, ignoring case) and `retention_change_pp` is not `None`. With no brief nothing of this exists and the family has no entry.

**Replay**: the `answer` of a `map` call is the object of five strings. A hand-written answer quotes the case's brief (`tests/case/`) and nothing else.

### 5.2 The draft task `draft`

`draft.build_request(ledger, gates, closed)` builds `Request(task="draft", system=..., content=..., schema=draft_schema(closed))`.

- **system** states, in the writer's words, each of these (no figure of the run is written into it):
  1. who writes, that code checks every sentence, and that a sentence that still fails after the repairs is left out;
  2. the answer form `{"sentences": [...]}` and the fourteen fields, each with the place it stands in (section 6.1);
  3. the caps: sentences per section, characters per sentence (400, 500 for a frame F4, 650 for a product action), at most 16 cites, each id once;
  4. one claim per sentence; every figure and date is the one of a cited entry, written with its unit and its hedge; a sentence that names a window cites the `window` entry;
  5. the eight sections, the kinds each allows and the families each may cite (section 6.2);
  6. that the brief reaches the report only through the `premise` section;
  7. the classes of word that are refused (the lists are code; a failing sentence gets the refused word back in its problem line), the event frames F1 to F6 as templates, the shape of a reason and the two forms of a product action;
  8. `analyst_iv.fence.DATA_HANDLING`.
- **content**, in this order: the gate statement (`gates.statement(gates)`: the checks, the range, the blockers, the actions allowed, the events offered, per event the conditions it fails); the closed sets (the closed-set lines of the Mapping block); the ledger inside one `fence.fence("ledger", ledger.render())` block (one line per entry as `Ledger.render()` writes it; a withheld entry shows `WITHHELD`, so that the model sees that it cannot be cited).
- **schema**: `draft.draft_schema(closed)`, section 5.4.

### 5.3 Repairs, drops and what the draft step returns

`verify.run_draft` is `run_with_repairs(request, proposer, parse=lambda text: parse_report(text, closed), check=lambda report: verify(report, ledger, gates, closed), max_repairs=request.max_repairs, on_attempt=on_attempt)` ; `max_repairs` is `analyst_iv.repair.DEFAULT_MAX_REPAIRS` (2), so at most three calls per task.

- `parse_report` raises `repair.AnswerError` listing every structural violation (each one a `SCHEMA` problem with `where="answer"`); after the last attempt a draft that is still malformed is exit 4.
- `verify` returns, in this order: `draft.check_sizes`, `check_evidence`, `check_figures`, `check_binding`, `check_claims`, `check_gates`, `check_reasons` (section 6.3). A sentence with several faults gets one problem per fault in one round. Each rule gives a sentence at most `draft.MAX_PROBLEM_LINES` lines (`first_lines`, then the one line `more_lines` writes), and the whole feedback is cut at slice 1's `MAX_FEEDBACK_LINES`.
- After the last attempt: `drop_failed` removes every sentence with a problem; then `verify_reasons.conditions_on_kept_set(kept, gates)` reads conditions 5 and 7 of the gate on what is left (an `investigate` sentence that was dropped no longer discharges the action that rests on it), and what fails is dropped as well, until the kept set is stable. The result is `DraftOutcome(kept, dropped, log)`; `Dropped.problems` keeps every problem of the sentence.
- A dropped sentence is listed under Not supported by code and place and never by text (section 9.2); `diagnosis.json` keeps the raw answers verbatim in `attempts` (section 9.3), which is the audit log and the way a replay file is made from a live run.

### 5.4 The two schemas

Both pass slice 1's `api_schema_problems`: the only keywords are `type`, `properties`, `required`, `items`, `enum` and `additionalProperties`; every object lists all its properties as required and has `additionalProperties` false; no `maxItems`, `maxLength`, `integer` or `null` (so the caps of section 6 are code checks, the ages and the numbers of `expect` are string enums, and `none` stands for an unused field). The test of the stubs' constants (`PREMISE_SCHEMA`) and of `draft_schema` runs `api_schema_problems` on the case's schema and on the schema of a run without retention and without events.

The draft schema is `{"sentences": [<sentence>]}`; the sentence has the fourteen required properties below, in this order. Every enum is built per run from `ClosedSets` and the registered lists; a set that is empty leaves only `none`. The example column is the case with file set B: the enums of a schema prototype that the plan ran on the case, compared with the stub constants.

(spliced from `draft.SECTIONS`, `KINDS`, `hypotheses.CAUSE_KINDS`, `PREDICTS`, `PRODUCT_CHECKS`, `parameters.READ_SOURCES`, `AUDIT_SOURCES`, `gates.ACTIONS` and the plan's schema prototype)

| Property | Wire form | Built from | Example (file set B) |
| --- | --- | --- | --- |
| `section` | string enum | `ClosedSets.sections` | premise, what_moved, range, where, coincides, reasons, conclusions, recommendations |
| `text` | string | a string; the caps are code checks (section 6.1) | free text |
| `cites` | array of strings | an array of strings: ledger ids; at most 16 is a code check | ledger ids as strings |
| `kind` | string enum | `draft.KINDS` | describes, accounts, coincides, hypothesis, acts |
| `metric` | string enum | the run's metrics, then `none` | Daily active players, D1 retention of installs, Active players in the window, none |
| `windows` | string enum | fixed | W1, W0, none |
| `segment` | string enum | `ClosedSets.segments`, then `none` | all, platform=iOS, platform=Android, country=US, country=ROW, platform=iOS;country=US, platform=iOS;country=ROW, platform=Android;country=US, platform=Android;country=ROW, none |
| `event` | string enum | every logged event, then `none` | ev1, ev2, ev3, ev4, ev5, ev6, none |
| `age` | string enum | the declared ages written as strings, then `none` | 1, none |
| `cause_kind` | string enum | `hypotheses.CAUSE_KINDS`, then `none` | release_content, acquisition, campaign, holiday, instrumentation, other_external, none |
| `predicts` | string enum | `hypotheses.PREDICTS`, then `none` | segment_holds_movement, rate_moves_with_movement, new_players_move_with_movement, none |
| `check` | string enum | `PRODUCT_CHECKS`, one `split_by <dimension>` per dimension, `break_location_by_age` only with a retention table, `instrumentation_audit <source>`, `read_source <source>`, then `none` | rollback, pause, holdout, ramp, experiment, split_by platform, split_by country, break_location_by_age, instrumentation_audit sdk_changelog, instrumentation_audit server_logs, instrumentation_audit tracking_plan, read_source acquisition_calendar, read_source marketing_calendar, read_source holiday_calendar, read_source release_notes, read_source sdk_changelog, read_source store_listing_history, read_source incident_log, read_source tracking_plan, read_source experiment_readout, none |
| `expect` | object | an object of six enums (below) | see below |
| `action` | string enum | `ClosedSets.actions`, then `none` | provide_data, rerun_when_complete, fix_tracking, monitor, investigate, run_check, product_action, none |

The six properties of `expect`, each a string enum with `none` for an unused field:

| Property | Values (file set B) |
| --- | --- |
| `metric` | Daily active players, D1 retention of installs, Active players in the window, none |
| `segment` | all, platform=iOS, platform=Android, country=US, country=ROW, platform=iOS;country=US, platform=iOS;country=ROW, platform=Android;country=US, platform=Android;country=ROW, none |
| `relation` | inside_range, outside_range, none |
| `within_days` | 7, 14, 28, none |
| `share_percent` | 5, 10, 20, none |
| `duration_weeks` | 1, 2, 4, none |

`event` lists every logged event (an event that is not offered for a product action is refused by the gate, not by the schema); `ClosedSets.offered_events` holds the open ones. `action` holds the actions the gates allow this run (`ClosedSets.actions`) and `none`. A `check` of a product test (`rollback`, `pause`, `holdout`, `ramp`, `experiment`) is always in the enum; a hypothesis that uses it in `reasons` is refused by D15.

### 5.5 The replay file

`--replay` reads slice 1's format, a JSON object:

```
{"format": "analyst-iv-replay/1", "origin": "hand-written",
 "calls": [{"task": "map", "answer": {...}}, {"task": "draft", "answer": {"sentences": [...]}}]}
```

- `format` and `origin` are required and exact: slice 1's reader refuses a file without them (`ProposerError`, exit 4). `origin` has one value, `hand-written`, because nothing records a live answer; a replayed run says so in Provenance and in the key `replay_origin` of `diagnosis.json`.
- `calls` are served per task in file order: one `map` call (the premise), then one to three `draft` calls (the answer and its repairs). `--replay` may be given more than once, and the calls of several files merge per task in file order. A call asked for after the last one is a `ProposerError` (`the replay has only <n> <task> call(s), but another was needed`), exit 4.
- `answer` is an object, an array or a string. An object or an array is written back as JSON with `ensure_ascii=False`; a string is served as it is, so a malformed answer is written as a string.
- The `map` answer is the object of five strings (section 5.1); the `draft` answer is `{"sentences": [...]}` with the fourteen fields of section 6.1 in their wire form.
- `cites` holds ledger ids, and an id is never typed (section 0.2, rule 3). A replay that a test commits holds locations in `cites`; the test resolves them against the ledger of the run and writes the file that the command reads into a temporary folder, as the retention replay of T36 does.

## 6. The typed sentence and the rules

### 6.1 The fourteen fields

`draft.parse_report(text, closed)` reads `{"sentences": [...]}`, numbers the sentences `S1`, `S2`, ... in the order written (the model never writes an id), and maps the wire form to `draft.Sentence`: the string `none` becomes `None`; `age` becomes an `int`; `cites` stays a tuple of strings in the order written, repeats kept (D1 refuses them); `expect` is `None` when its six strings are all `none`, else an `Expect` holding the six strings as written (`metric` and `segment` stay `none` when unused). It raises `AnswerError` listing every violation: a property missing or extra, a value that is not in its enum, `cites` that is not a list of strings, `expect` that is not an object of the six properties.

| Field | Wire form | Place |
| --- | --- | --- |
| `section` | enum: `ClosedSets.sections` | every sentence |
| `text` | string | every sentence; at most 400 characters (500 for a `coincides` sentence with the frame F4, which coincides with the F4 cap; 650 for a product action) |
| `cites` | array of strings: ledger ids | every sentence; at least 1, at most 16, each once (D1) |
| `kind` | enum `describes accounts coincides hypothesis acts` | every sentence |
| `metric` | enum: the run's metrics and `none` | the metric the sentence is about; `none` for a sentence that cites only `installs` entries |
| `windows` | `W1`, `W0`, `none` | a sentence about the base window is `W0` |
| `segment` | enum: `all`, the top segments, `(other)`, each log scope, the top crossed cells, `none` | the one segment the sentence is about |
| `event` | enum: `ev1`.. and `none` | the one event the sentence is about |
| `age` | enum: the declared ages as strings and `none` | a sentence about retention |
| `cause_kind` | enum of the six cause kinds and `none` | kind `hypothesis` and kind `acts` only |
| `predicts` | enum of the three predictions and `none` | kind `hypothesis` only |
| `check` | enum (section 5.4) | kind `hypothesis` only, and the `split_by <dimension>` of a `describes` `investigate` sentence |
| `expect` | object of six strings | action `run_check` only |
| `action` | enum: `ClosedSets.actions` and `none` | section `recommendations` only |

A field outside its place is `D15` with the phrase `placement`. `expect` carries `metric` and `segment` (the sentence's own), `relation`, `within_days`, `share_percent` and `duration_weeks`; the support line of contract 9.4 reads `within_days` for `rollback` and `pause` and `share_percent` and `duration_weeks` for `holdout`, `ramp` and `experiment`; a value that no line reads is `none`; `relation` is `inside_range` for `rollback` and `pause` and `none` otherwise (`outside_range` is in the enum and no line reads it; section 12, item 14).

### 6.2 Sections

The table is `draft.SECTION_RULES` (kinds, families a sentence may cite; `None` is any computed family) with the caps of `parameters.MAX_SENTENCES`. A `describes` or `accounts` sentence in `what_moved`, `range` and `where` writes at least one figure or date that a cited entry holds (D2); brief paragraphs (the parsed entries) are cited by `premise` sentences only (D3). The `premise` section exists only when a brief was given and its premise was read; `closed.sections` leaves it out otherwise. The sections print in this order with these titles: Premise, What moved, Outside the usual range?, Where, What coincides, Reasons, Conclusions, Recommendations.

(spliced from `draft.SECTION_RULES` and `parameters.MAX_SENTENCES`)

| Section | Kinds | May cite | Cap |
| --- | --- | --- | --- |
| `premise` | describes | `premise`, `movement` (the headline's and the other metric's), `split` (rank), `event` (the resolved cause), `retention` (the `definition` entry, beside a retention figure), brief paragraphs (parsed: only here) | 5 |
| `what_moved` | describes | `movement`, `window`, `check`, `retention` (the `definition`) | 4 |
| `range` | describes | `range`, `looks`, `check`, `movement`, `window`, `parameters`, `retention` (the `definition`) | 4 |
| `where` | describes, accounts | `split`, `funnel`, `retention`, `installs`, `lifecycle`, `movement`, `window`, `looks`, `check` | 16 |
| `coincides` | coincides, describes | `event`, `relation`, `candidates`, `coverage`, `range`, `movement`, `window`, `contrast`, `retention` (the `definition`), `installs`, `parameters` (`L`) | 6 |
| `reasons` | hypothesis | any computed family | 6 |
| `conclusions` | describes, accounts, coincides | any computed family; every id is cited by a sentence of the sections `what_moved`, `range`, `where` and `coincides` of the same draft (D1) | 4 |
| `recommendations` | describes, hypothesis, acts | any computed family; `parameters` | 6 |

The sentences of `conclusions` may cite only ids that a sentence of the sections `what_moved`, `range`, `where` and `coincides` of the same draft cites (D1; the committed contract calls them sections 2 to 5 of the report, which leaves out `premise`). `D1` text caps and cite counts are checked by `verify_evidence`; the per-section caps are `draft.check_sizes` (code `SCHEMA`, `where` the sentence id, repairable).

### 6.3 Problem codes and the Fail phrase

`analyst_iv.problems.Problem(code, where, message, repairable)` is used unchanged; `Problem.line()` is `[<code>] <where>: <message>`. `code` is the rule id of the contract row (`D1` to `D19`, nothing finer) or `SCHEMA`; `where` is a sentence id (`S3`), a path (`header.current`) or `answer`. Every problem the draft checks give is repairable.

**The Fail phrase.** Each Fail cell of the contract ends with the problem code and a short reason (`D1 cites nothing`, `D13 frame slot`, `D16 condition 7`). A test asserts `f"{problem.code} {problem.message}".startswith(<that phrase>)`. So a message starts with the reason words of its row, then goes on with the detail the model needs (the entry, the figure, the allowed values). A rule that has several Fail phrases has one message start per phrase. No message starts with the code.

Where the rules are checked (default; a test asserts the code, not the module):

| Check | Module | Rules |
| --- | --- | --- |
| sizes | `draft.check_sizes` | `SCHEMA`: sentences beyond the cap of their section |
| 1 | `verify_evidence` | D1 |
| 2 | `verify_figures` | D2, D3, D4 |
| 3 | `verify_binding` | D5, D9, D10, D11, D13, D19 (the cites and fields parts) |
| 4 | `verify_claims` | the word classes: D6, D8, D9, D10, D12, D13, D14, D15, D18, D19 |
| 5 | `verify_gates` | D7, D8, D18 |
| 6 | `verify_reasons` | D15, D16; D13 when an event's relation is not cited |
| after the draft | `report.missing_blockers` | D17: the final text holds every printed blocker line and the notice; not a Problem, a `RuntimeError` |

`verify_claims.WORD_CLASSES` holds the 17 classes of contract 8.4 as data, every form written out; the test of the each-form rule copies the lists from the contract into the test as data and asserts that each form is refused in the context its row names.

## 7. Gates

`gates.compute_gates(ledger, header=, events=, has_brief=)` reads the check states, the ranges and the other families from the ledger it is given (never from typed values passed beside it), and is recomputed from any ledger a test edits (a recipe fixture overrides entries, then calls it). The result `Gates` holds `checks` (rebuilt from the seven `check` entries), `range` (the headline's `W1` rank and the base window's: a `RangeView`), `blockers`, `premise_state`, `actions` and one `EventGate` per logged event (`()` without a log).

### 7.1 The seven conditions

(the third column is when the condition is decided)

| # | Condition | Decided by | State word |
| --- | --- | --- | --- |
| 1 | No data check failed (a not_checkable one is named in the sentence, cited through `gate.unread`) | code, before the draft | `pass` or `FAIL` |
| 2 | The move is outside the usual range with the history an action needs | code, before the draft | `pass` or `FAIL` |
| 3 | The split concentrates in the event's scope | code, before the draft | `pass` or `FAIL` |
| 4 | The event precedes the onset within L days and the onset is located | code, before the draft | `pass` or `FAIL` |
| 5 | The overlapping events are stated, the coverage caveat is printed and, when the rival fits, the installs are stated | the draft: `verify_reasons`, on the sentences | `sentence` |
| 6 | None of the fits of every `predicts` that the event's cause kind allows is `does_not_fit`; each `cannot_say` but `none` is named in the sentence by its unread phrase | code, before the draft | `pass` or `FAIL` |
| 7 | No rival has a distinguishing prediction whose fit is not `does_not_fit`, unless an `investigate` sentence for that rival comes earlier in the report | the draft: `verify_reasons`, on the order of the sentences | `order` |

Per event, code decides conditions 1 to 4 and 6 before the draft; the printed state words of a gate-line row are `pass` and `FAIL` for those, `sentence` for 5 and `order` for 7. The model is offered an event for a product action only when its `gate.state` is `open`; conditions 5 and 7 are checked by `verify_reasons` on the draft and again on the kept set.

### 7.2 Actions

`gates.allowed_actions(gates)` returns the actions the ranges, the checks and the event gates allow, in `ACTIONS` order; `draft.ClosedSets.actions` is that set. `run_check` and `product_action` are in it when at least one event is offered (`gates.offered_events(gates)` is not empty). The recommendations print in the order of this list.

(spliced from `gates.ACTION_RULES`)

| Action | Allowed when |
| --- | --- |
| `provide_data` | `n` below `n_min`, `p_min` above `p_reference`, or a not_checkable check that an input would clear |
| `rerun_when_complete` | `partial_window` failed |
| `fix_tracking` | `rows_complete`, `parts_sum_to_total` or `players_tie_out` failed, or `definition_or_tracking_change` failed |
| `monitor` | the headline is `within` and no check failed |
| `investigate` | no check that withholds failed; the headline is `beyond_all`; after `definition_or_tracking_change` failed, only `instrumentation_audit` and `read_source`; below `n_min`, only `split_by` |
| `run_check` | the seven conditions for the declared event |
| `product_action` | the seven conditions for the declared event; the cause kind of the event has a product test |

### 7.3 `gate.state`

The first of these that applies, in this order. The order is the contract's row with one move: the row lists the relations state third, and its own ratio fixture (every `gate.state` of a ratio headline reads that state) needs it first (section 11.1, item 6; section 12, item 5):

1. `closed: relations are computed for additive headlines`: the headline kind is not additive;
2. `closed: the cause kind <k> has no product test (9.1)`: the event's cause kind has no product test (`CAUSE_TABLE`; `<k>` its name);
3. `closed: the campaign has no product test (9.1)`: a campaign event whose text holds a pause word (`hypotheses.PAUSE_WORDS`) or whose own `new_players_move_with_movement` fit is `fits`;
4. `closed: no onset on a day pair`: the basis is `day_vs_week_earlier`;
5. `closed at condition <n>: <reason>`: the first failing condition among 1 to 4 and 6;
6. `open`: conditions 1 to 4 and 6 hold and the cause kind has a product test.

The reasons after `closed at condition <n>:` (defaults; section 12, item 5): 1 `a data check failed`; 2 `the move is not outside the usual range with the history an action needs`; 3 `the scope did not move with the net change`; 4 `the onset is not located` or `the event does not precede the onset within 14 days` (the number is `L`); 6 `<predicts> does_not_fit`, the failing predictions joined by `, `.

The six events of the case on the three file sets, pinned as strings by the tests of T28 and T35:

| Event (kind, scope) | A: no retention table | B: two-week table | C: six-week table |
| --- | --- | --- | --- |
| ev1 Android 3.1 (release, `platform=Android`) | `closed at condition 3: the scope did not move with the net change` | same | same |
| ev2 iOS 3.2 (release, `platform=iOS`, 46 days before the onset) | `closed at condition 4: the event does not precede the onset within 14 days` | same | same |
| ev3 Halloween event (campaign, `all`) | `closed at condition 4: the event does not precede the onset within 14 days` | `closed: the campaign has no product test (9.1)` | same as B |
| ev4 Android 3.5 (release, `platform=Android`) | `closed at condition 3: the scope did not move with the net change` | same | same |
| ev5 iOS 3.4 (release, `platform=iOS`) | `open` | `open` | `closed at condition 6: rate_moves_with_movement does_not_fit` |
| ev6 US Thanksgiving (holiday, `all`) | `closed: the cause kind holiday has no product test (9.1)` | same | same |

### 7.4 `gate.rival` and `gate.unread`

`gate.rival`: one clause per rival, `acquisition` first (it is in every event's gate), then each other event of the candidate window whose cause kind differs, joined by ` / `. A clause is `<ev or acquisition> (<kind>): <distinguishing prediction> <fit>; discharged only by a read_source of <sources>`, with `<kind>` left out for `acquisition`, `<fit>` as `hypotheses.Fit.state` (a `cannot_say` adds its unread phrase in brackets) and `<sources>` the registry of the rival's cause kind joined by `, ` and ` or ` before the last (`acquisition_calendar, marketing_calendar or store_listing_history` for acquisition; `marketing_calendar` for a campaign; `release_notes or sdk_changelog` for a release). For a headline that is not additive the clause is `acquisition: not computed`; after a failed check `acquisition: not read`; both leave `gate.unread` at `nothing` (defaults, section 12, item 5).

`gate.unread`: the `not_checkable` checks by their short names, then the unread phrases of the event's fits (`hypotheses.UNREAD_PHRASES`), joined by `, `; `nothing` when there are none. A product action cites this entry in place of each `not_checkable` check entry (contract 8.6, D16) and names every check and phrase it lists, in the entry's words.

### 7.5 The gate line

`tables.gate_line(gates, ev, *, final)` returns the lines of one event's gate; `EventGate.line` is the same lines (with `final` false) joined by `\n`. Format:

```
<ev> <name> (<kind>, scope <scope>): gate.state <state>[; a product action only after condition 7 is met]
  <n> <pass|FAIL|sentence|order>; <reading>
          <continuation of the reading, indented 10 spaces>
```

`<name>` is the text of the event before its first colon, else the whole text; `<scope>` as the log writes it (`all` for none); the tail `; a product action only after condition 7 is met` stands only while `gate.state` is `open`. Seven numbered lines always follow. A line whose entries do not exist (no relation for a ratio headline, a day pair or an event without an onset) or whose entries a failed data check withheld prints `not read` and the words of the `gate.state` that says why. The ev5 line on the case with the two-week table (file set B), as the contract prints it:

(spliced from the committed contract)

```
ev5 iOS 3.4 (release, scope platform=iOS): gate.state open; a product action only after condition 7 is met
  1 pass; not checkable, to be named: partial window, late-arriving data, definition or tracking change
  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within (no base_window_unusual)
  3 pass; scope_moved yes: 107.5% of the net change against 71.2% of the base
  4 pass; onset 2026-11-23, lag 4 days, in the window
  5 sentence; 2 other events within 14 days of the onset, 1 in its scope, the log may be incomplete, the installs statement; coverage caveat printed
  6 pass; segment_holds_movement same sign, size not read (predicted by any cause confined to platform=iOS);
          rate_moves_with_movement cannot_say (the retention contrast has too few comparable cohort days)
  7 order; rival acquisition: new_players_move_with_movement fits (iOS installs -49.40%, below the base week on 7 of 7 days, first on 2026-11-23);
          needs an investigate sentence for platform=iOS with read_source acquisition_calendar, marketing_calendar or store_listing_history earlier in the report
```

What each line holds (every figure is the text of an entry; nothing is recomputed):

| Line | Reading |
| --- | --- |
| 1 | `pass; not checkable, to be named: <short names>` (just `pass` when none), or `FAIL; <short names> failed` |
| 2 | `pass; beyond_all, n <n>, p_min <p_min> (at most <p_min_act>); base window <position> (no base_window_unusual)`; when the base window is `beyond_all` the parenthesis reads `(base_window_unusual)`, on the line of every event |
| 3 | `pass; scope_moved yes: <scope_share>% of the net change against <scope_share_base>% of the base`; a withheld share prints `scope_moved <yes or no or cannot_say>` and no share |
| 4 | `pass; onset <date>, lag <n> days, in the window`; failing: `FAIL; the onset is not located`, `FAIL; no onset was found: ...` (item 25 (l)), `FAIL; the event does not precede the onset within <L> days`, or, for an onset that was not read, `FAIL; not read (<gate.state>)` (item 25 (x)) |
| 5 | `sentence; <overlaps> other events within <L> days of the onset, <overlaps_in_scope> in its scope, the log may be incomplete[, the installs statement]; coverage caveat printed` (the installs statement stands only while the rival fits) |
| 6 | `pass;` and one clause per `predicts` the cause kind allows, each `<predicts> <fit>` with a `cannot_say` followed by its unread phrase in brackets and `segment_holds_movement` followed by `predicted by any cause confined to <scope>`; `FAIL; <predicts> does_not_fit (<reading>)` when one does not fit |
| 7 | `order; ` one clause per rival as in `gate.rival` with its reading, then `needs an investigate sentence for <segment> with read_source <sources> earlier in the report` |

The other forms the contract states, as fixed texts: line 6 on file set C, line 6 and line 7 without a retention table, `gate.state` on file set C, and line 7 in the final report. They are in section 8.

The gate line is printed twice: once for every event in the section What coincides (`final` false: the pre-draft text, the same as in the prompt's statement), and once after each kept `run_check` or `product_action` of that event with `final` true, where line 7 reads as the fixed text of section 8 (`line7_final`), so that "line 7 printed again" is literally two printings. The final form generalises the contract's text: `7 discharged by a recommendation (`gate.rival`), not by a reading: rival <ev or acquisition> <still fits | cannot_say (<unread phrase>)> (<the reading>)` (section 12, item 5).

`gates.statement(gates)` is the gate statement of the prompt: lines for the checks (`<short name>: <state>`), the usual range (position, n, p_min, the base window), the codes of the blockers, the actions allowed, the events offered and, per event, `EventGate.line`.

### 7.6 Blockers

`gates.Blocker(code, text, clears, where)`. `text` is the template of `TABLE_NOT_SHOWN` with its `<placeholders>` filled by code (a check's short name, an event id, a dimension, a series, a number from an entry); `clears` is the clearing input; `where` names the check, event, series or dimension it is about (`""` for a standing one). One `Blocker` per instance (per failed check, per dimension, per event, per series), in the order of `BLOCKER_CODES`, instances in the order of their subject (checks in `CHECK_NAMES` order, events in log order, dimensions in column order). `blockers_printed(gates)` is every blocker computed; the printed line is `- <code>: <text> Clears with: <input>.` (`tables.blocker_line`), under Not shown, and a blocker whose clearing input is `none: ...` prints that text after `Clears with:`.

(spliced from `gates.BLOCKER_CODES`, `TABLE_NOT_SHOWN` and the contract's table)

| # | Code | When | Text printed (a default of this file) | Clears with |
| --- | --- | --- | --- | --- |
| 1 | `check_failed` | a check of contract 6 failed (named) | the check <short name> failed: <reason> | the corrected input |
| 2 | `check_not_checkable` | a check could not run (named) | the check <short name> could not be run: <reason> | the input in the check's entry |
| 3 | `history_short` | `n < n_min` | the headline has <n> earlier changes; fewer than <n_min> cannot be judged: history too short | more earlier periods |
| 4 | `five_percent_unreachable` | `n < 19` | a 5% level needs 19 earlier changes and there are <n> | 19 earlier changes |
| 5 | `base_window_unusual` | `W0` is `beyond_all`; printed beside condition 2 of every gate line | the base window is beyond all <n> earlier changes of its own | a current window after the break: `--current` and `--base` moved by whole weeks (another base is out of version 1) |
| 6 | `reversal` | the overall rate moves against every segment's rate (per dimension) | <dimension>: the overall rate moves against the rate of every segment: read the splits as marginal | none: a reading rule, the splits are marginal |
| 7 | `no_change_log` | the headline is `beyond_all` and no log is given | no change log was given and the headline is beyond all earlier changes | `--changelog` |
| 8 | `relations_not_computed` | a log is given and the headline is a ratio, funnel or retention, or the basis is a day pair | a change log is given, but relations, the gate and product actions need an additive headline on 7-day windows | none: relations, the gate and product actions need an additive headline on 7-day windows |
| 9 | `onset_not_located` | a log scope's series has an onset that is `not_located` (contract 4.3) | the onset of <series> is not located: the move began on or just before the base window's first day | `--current` and `--base` moved so that the base window starts before the fall |
| 10 | `log_coverage` | always with a log | The change log lists <N> events from <D1> to <D2>; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding. | none: a standing caveat |
| 11 | `overlaps` | per related event: `overlaps` above 0 | <ev> has <overlaps> other events within <L> days of the onset, <overlaps_in_scope> in its scope | none: the log's own completeness |
| 12 | `experiment_ramp_overlaps` | an `experiment_ramp` event overlaps | <ev> (experiment_ramp) overlaps the onset | its readout (`read_source experiment_readout`) |
| 13 | `new_players_not_read` | the rival acquisition's distinguishing prediction is `cannot_say` (no retention table, no lifecycle) | new players were not read: the prediction new_players_move_with_movement is cannot_say | a retention table (any cohort grain), or a players file on single-day windows |
| 14 | `contrast_not_comparable` | a logged event has no contrast: fewer than `contrast_min_days` comparable cohort days a side | <ev> has no retention contrast: fewer than <contrast_min_days> comparable cohort days a side | retention cohorts for 7 days before and 7 days from the event's start, whole weeks |
| 15 | `cells_not_observable` | a retention cell is `not_yet_observable` or `provisional` | <n> retention cells are not yet observable or provisional | wait, or `retention.lag_days` |
| 16 | `segment_sum_failed` | a dimension's rows do not add to the `all` row | the rows of <dimension> do not add to the all row | a corrected export |
| 17 | `identities_failed` | a lifecycle identity fails | a lifecycle identity fails | a corrected players file |
| 18 | `shares_withheld` | a dimension's shares are withheld (`gross_floor`) | the shares of <dimension> are withheld: the net change is small against the gross movements | none: a reading rule |
| 19 | `no_segment_above_floor` | no segment reaches `share_floor` | no segment of <dimension> reaches the share floor | none: "no single segment accounts for the change" |
| 20 | `segments_outside_top` | a dimension has more than `top_segments` values | <dimension> has <v> values; <v - top_segments> are outside the top <top_segments> | none: the printed table holds every row |
| 21 | `lifecycle_basis` | lifecycle is not offered on this basis | lifecycle is not offered on this basis | single-day windows or a weekly distinct headline |
| 22 | `time_of_year` | always | time of year was not assessed | not assessed: no annual seasonality or holiday model |
| 23 | `retention_no_history` | the retention range cannot be judged | the retention range cannot be judged: fewer than <n_min + 2> observable windows | earlier cohorts at the declared age |

The text templates are defaults of this file (section 12, item 2); the codes, the conditions and the clearing inputs are the contract's.

## 8. Fixed texts

Constants of `tables.py` (and of `gates.py` and `hypotheses.py` where the text is the words of an entry), each asserted by one parametrized test against the string below. Strings with `<...>` are templates filled by code. `line6_fail` and `line7_final` hold the figures of the contract's own case (the iOS cohorts of 2026-11-19..2026-11-25, the iOS installs): they show the form, code fills it with the figures of the run, and the test pins the case's string. The two texts that print `(9.1)` are quoted as the contract writes them (section 12, item 1).

(spliced from the committed contract; every text was found verbatim in it)

```
# notice: free-text product_action notice (contract 10)
This recommendation is in the model's own words and is checked only by the gate, the cites, the event frames and the word lists; a paraphrase of a causal recommendation can pass. Read it before it is used.
# reversal: reversal line under the splits (contract 10)
the overall rate moves against the rate of every segment: read the splits as marginal
# marginal: label of every split (contract 4.4)
marginal: the other dimensions are free to shift
# onset: sentence beside the onset rates (contract 4.3)
An onset is a timing aid, never a test
# support_back: support line, rollback and pause (contract 9.4)
support: `<metric>` for `<segment>` is back inside its usual range within `<within_days>` days
# support_holdout: support line, holdout, ramp, experiment (contract 9.4)
support: `<metric>` for `<segment>` is `<higher or lower>` in the holdout than in the exposed group after `<duration_weeks>` weeks, with `<share_percent>`% of the scope held out
# needs_series: data-needs line, rollback and pause (contract 9.6)
a series of the scope for `7 * k_weeks` days before the action and the days after it
# needs_counts: data-needs line, holdout, ramp, experiment (contract 9.6)
the exposed and the held-out counts of the scope, and the metric, per day
# line7_final: gate line 7 in the final report (contract 9.4)
7 discharged by a recommendation (`gate.rival`), not by a reading: rival acquisition still fits (iOS installs -49.40%, first below the base week on 2026-11-23)
# caveat: coverage caveat, entry text printed beside the events (contract 4.9)
The change log lists N events from D1 to D2; it may be incomplete: a cause that is not logged cannot be found, and an event that precedes the movement is a filter result, not a finding.
# looks: looks line (contract 10)
k of m looks exceeded
# history_short: registered phrase for a short history (contract 8.2, 8.5)
cannot be judged: history too short
# state_nokind: gate.state (contract 3.4)
closed: the cause kind <k> has no product test (9.1)
# state_campaign: gate.state (contract 3.4)
closed: the campaign has no product test (9.1)
# state_ratio: gate.state (contract 3.4)
closed: relations are computed for additive headlines
# state_daypair: gate.state (contract 3.4)
closed: no onset on a day pair
# state_cond: gate.state (contract 3.4)
closed at condition <n>: <reason>
# state_cond6: gate.state, retention6w (contract 9.4)
closed at condition 6: rate_moves_with_movement does_not_fit
# onset_unlocated: condition 4 reason (contract 9.4)
the onset is not located
# gate_head: first line of a gate line (contract 9.4)
gate.state open; a product action only after condition 7 is met
# line6_fail: line 6 on retention6w (contract 9.4)
FAIL; rate_moves_with_movement does_not_fit (iOS cohorts 2026-11-19..2026-11-25: 45.57% against 42.65% in the 7 days before, +2.92 pp, 95% interval +0.60 to +5.23 pp)
# line6_noret: line 6 without a retention table (contract 9.4)
rate_moves_with_movement cannot_say (retention was not read)
# line7_noret: line 7 without a retention table (contract 9.4)
rival acquisition: new_players_move_with_movement cannot_say (new players were not read), which does not discharge it
# u_share: unread phrase (contract 9.2)
the scope's share was not read
# u_ret: unread phrase (contract 9.2)
retention was not read
# u_contrast: unread phrase (contract 9.2)
the retention contrast has too few comparable cohort days
# u_zero: unread phrase (contract 9.2)
the retention contrast does not exclude zero
# u_column: unread phrase (contract 9.2)
the scope is not a segment column of the retention table
# u_new: unread phrase (contract 9.2)
new players were not read
# u_floor: unread phrase (contract 9.2)
installs changed by less than the move floor
# u_none: none is always cannot_say (contract 9.2)
client and server counts; break location by install day
# confined: words added to segment_holds_movement (contract 9.2)
predicted by any cause confined to <scope>
# inst_read: installs without a retention table (contract 4.9)
the installs of the scope were not read
# inst_daily: installs with 7-day cohorts (contract 4.9)
the daily installs of the scope were not read
# no_single: clearing text of no_segment_above_floor (contract 9.5)
no single segment accounts for the change
# time_of_year: clearing text of time_of_year (contract 9.5)
not assessed: no annual seasonality or holiday model
# incomplete: statement every product action holds (D16)
the log may be incomplete
```

## 9. The report

### 9.1 `diagnosis.md`

Sections in this order; a section is written only when it has something to put in it. Titles are the design's.

```
# Analyst's IV diagnosis: <metric>        headline: then the status line and the run kind (below)
## Inputs                                 one line per file
## Mapping                                the header as parsed, windows, basis, premise state, closed sets
## Questions                              only when exit 5 (section 4.3 lists what such a report holds)
## Data checks                            the seven checks, each with the input that would make it checkable
## Parameters                             the 20 entries
## Premise                                only with a brief: the model's sentences, then the named-cause row
## What moved                             the movement table, then the sentences
## Outside the usual range?               the range table, the onset lines, the looks line, then the sentences
## Where                                  the splits (every row, marginal), the crossed split, the reversal lines,
                                          funnel, retention, installs, lifecycle; then the sentences
## What coincides                         the events table with the evidence level and the chance count, the gate
                                          line of every event, then the sentences
## Reasons                                each sentence followed by its fit line
## Conclusions
## Recommendations                        in the order provide_data, rerun_when_complete, fix_tracking, monitor,
                                          investigate, run_check, product_action; a run_check is followed by its support
                                          line, its data-needs line and its gate line (final), a product_action by the
                                          notice and its gate line (final)
## Not shown                              every blocker line (section 7.6)
## Not supported                          only when something was dropped
## Provenance                              versions, where the answers came from, one line per model attempt
```

- **Headline**: `# Analyst's IV diagnosis: <metric>` (without `: <metric>` before the header is read), then `- status: <ok | trimmed (<n> sentence(s) not supported) | needs_answers>` and `- run: <with a model | replayed from hand-written answers | no model: the premise and the draft were not requested | stopped: answers are needed>` (defaults, section 12, item 3).
- **Inputs**: `- <file>: <kind>, <bytes> bytes, sha256 <hex>` per `InputRecord`, then each note of `Inputs.notes`.
- **Mapping**: `- header (source: <source>)` with one `  - <key>: <value>` per key of the header as parsed (`time_zone` adds `a label: nothing is converted`); `- windows: current <range>; base <range>; the window before it <range>` with the window words of section 2.4; `- basis: <basis>`; `- premise: <no brief | read | no model: the premise and the draft were not requested>`; and, once the closed sets exist, one `- <name>: <values>` line for each of the sections, metrics, segments, events (with the offered ones marked), ages, `split_by` dimensions, `read_source` sources, `instrumentation_audit` sources, the `expect` values and the actions. Nothing is printed for the closed sets of a run that has no draft step.
- **Sentences**: `- S<n> (<kind>[, <segment>][, <event>]): <text>`, then one line per cited entry `  - <id> [<trust>] <label>: <text>` cut at the cut of the copied report (300 characters, "..." appended), then the lines that belong to it (fit line, support line, data-needs line, notice, gate line). Every text that came from a file or a model goes through `tables.escape_prose` (tables and code spans through `code_span`).
- **Not supported**: `- S<n> (<section>): rules <codes>` then one line per problem `  - [<code>] <where>`: code and place, never the text of the sentence or of a message.
- **Provenance**: `- Analyst's IV Diagnose <version>`, `- Analyst's IV <version>`, `- Answers: from a live model call; nothing was replayed.` or `- Answers: replayed from hand-written replay files; no model was called.` or `- Answers: none were asked (--no-model).`, then `Model calls:` and one line per attempt in the form of the progress line of section 1.5.
- **Tables** come from `tables.py`: one function per item, each returning lines; none rounds or recomputes a figure; each reads entries by location (`locations.make`, then the ledger) and prints a withheld entry as the word `withheld` with the failed check named. `tables.split_tables` also reads `Computed` for the rows beyond `top_segments`, which are withheld the same way as the ledger's.

### 9.2 What is never printed

The text of a dropped sentence, the text of a problem message (Not supported gives code and place), and any figure that no entry holds.

### 9.3 `diagnosis.json`

UTF-8, `indent=2`, `allow_nan=False`, `ensure_ascii=False`, keys in this order, one final newline. A `Fraction` is written as the string `<numerator>/<denominator>`.

| Key | Content |
| --- | --- |
| `report_version` | `report.REPORT_VERSION` (1) |
| `analyst_iv_diagnose_version`, `analyst_iv_version` | the two package versions |
| `status` | `ok`, `trimmed` or `needs_answers` |
| `replay_origin` | `null` for a live run, else `hand-written` |
| `inputs` | `[{file, kind, bytes, sha256}]` |
| `mapping` | `{header: {key: value}, source, windows: {current, base, before}, basis, premise_state, closed_sets}`; `null` where unknown |
| `questions` | `[{kind, path, text}]` |
| `parameters` | the 20 rows: `[{name, stat, text, used_by, note}]` |
| `gates` | `null` for a stopped run, else `{checks, range, blockers: [{code, text, clears, where}], premise_state, actions, events: [{ev, state, open, conditions: [{number, state, text}], rivals, fits, unread, line}]}` |
| `ledger` | `Ledger.to_json()` |
| `sentences` | the kept sentences with the 14 typed fields as the model wrote them (`none` kept as `None`) and `cites` |
| `dropped` | `[{id, section, problems: [{code, where}]}]`: no text, no message |
| `verification` | `{rules: ["D1", ..., "D19"], problems_left: [], blockers_missing: []}`: the lists are empty in a written file (a sentence with a problem was dropped; a missing blocker is exit 3) |
| `attempts` | `[{task, subject, attempts: [{number, model, usage, answer, problems, feedback_sent}]}]` with the raw `answer` text verbatim: the audit log, and how a replay file is made from a live run |

### 9.4 Writing

`report.write_outputs(diagnosis, out_dir, *, force=False)` creates the folder if needed, writes `.diagnosis.md.part` and `.diagnosis.json.part`, then renames each to its name (`os.replace`), and returns `OUTPUT_NAMES`. It raises `FileExistsError` when either name already exists and `force` is false, and the `OSError` of a failed write. With `force` the old results are replaced file by file. `render_json(diagnosis)` returns the text; `json.loads(render_json(d))` gives the object above.

## 10. The module map and the order of creation

The 37 modules of `src/analyst_iv_diagnose/`, each with the task that creates it (a path in the task's `source_files`, or the `dest` of one of its copies) and the tasks that edit it (a path in `modifies_existing`). The import layer is computed from the imports the stubs write: layer 0 imports nothing of the package and a module of layer n imports only modules of lower layers (10 layers, 91 imports among the 37 modules, no cycle). `Imports` is what the stub imports, which is what its names and signatures need.

(spliced from the stubs and the task list)

| Module | Layer | Created by | Edited by | Imports |
| --- | --- | --- | --- | --- |
| `__init__` | 0 | T00 |  | none |
| `figures` | 0 | T19 |  | none |
| `parameters` | 0 | T03 |  | none |
| `periods` | 0 | T04 |  | none |
| `quotes` | 0 | T17 |  | none |
| `readers/__init__` | 0 | T00 |  | none |
| `readers/table` | 0 | T02 |  | none |
| `header` | 1 | T04 |  | `periods` |
| `inputs` | 1 | T02 |  | `readers/table` |
| `locations` | 1 | T03 |  | `parameters` |
| `premise` | 1 | T17 | T27, T35 | `quotes` |
| `rank` | 1 | T13 | T14 | `parameters`, `periods` |
| `readers/changelog` | 1 | T26 |  | `parameters`, `readers/table` |
| `readers/players` | 1 | T31 |  | `readers/table` |
| `hypotheses` | 2 | T15 | T28, T32, T35 | `header`, `parameters`, `readers/changelog` |
| `lifecycle` | 2 | T31 |  | `header`, `periods`, `readers/players` |
| `readers/breakdown` | 2 | T05 | T11 | `header`, `readers/table` |
| `readers/retention` | 2 | T33 |  | `header`, `readers/table` |
| `cohorts` | 3 | T33 |  | `header`, `periods`, `rank`, `readers/changelog`, `readers/retention` |
| `decompose` | 3 | T06 | T11 | `header`, `parameters`, `periods`, `readers/breakdown` |
| `quality` | 3 | T05 | T11, T27, T32, T34 | `header`, `periods`, `readers/breakdown`, `readers/changelog`, `readers/players`, `readers/retention` |
| `events` | 4 | T26 | T34 | `decompose`, `periods`, `rank`, `readers/changelog` |
| `gates` | 4 | T07 | T12, T14, T15, T27, T28, T32, T34, T35 | `header`, `hypotheses`, `quality`, `rank`, `readers/changelog` |
| `computed_table` | 5 | T07 | T12, T14, T17, T27, T32, T34 | `cohorts`, `decompose`, `events`, `header`, `lifecycle`, `parameters`, `periods`, `premise`, `quality`, `rank`, `readers/changelog` |
| `draft` | 5 | T16 | T29, T36 | `gates`, `header`, `hypotheses`, `parameters` |
| `tables` | 6 | T08 | T12, T14, T24, T27, T28, T29, T32, T34 | `computed_table`, `draft`, `gates`, `header`, `parameters` |
| `verify` | 6 | T25 |  | `draft`, `gates` |
| `verify_binding` | 6 | T22 | T30, T36 | `draft` |
| `verify_claims` | 6 | T20 | T21, T30, T32, T36 | `draft`, `gates` |
| `verify_evidence` | 6 | T18 |  | `draft` |
| `verify_figures` | 6 | T19 |  | `draft` |
| `verify_gates` | 6 | T23 | T29 | `draft`, `gates` |
| `verify_reasons` | 6 | T23 | T29 | `draft`, `gates` |
| `report` | 7 | T09 | T24 | `computed_table`, `draft`, `gates`, `header`, `parameters`, `tables` |
| `cli` | 8 | T10 | T25, T27, T32, T34 | `report` |
| `diagnose` | 8 | T10 | T17, T25, T27, T32, T34 | `computed_table`, `gates`, `header`, `inputs`, `periods`, `premise`, `quality`, `readers/breakdown`, `report` |
| `__main__` | 9 | T10 |  | `cli` |

### 10.1 Import layer and build order

The import layer says which module may import which. It is not the build order, which is the task list's: a task goes after every task that creates or last edited a file it quotes. Two cases that look odd are right. `premise` (import layer 1) is created by T17, after `computed_table` (layer 5) by T07, so `computed_table` cannot import it at creation (section 10.2). `report` (layer 7, T09) needs `tables` (layer 6, T08) for `escape_prose` and `code_span`, and T09 depends on T08.

### 10.2 Late imports

A creator cannot import a module that does not exist yet. Sixteen imports of the stubs are of that kind: the imported module is created by a task that is not before the importer's creator. Each is written by the task of the `Added by` column, an editor of the importer, once the imported module exists; until then the names of the importer that need it are written as item 3 of section 10.3 says.

(spliced from the stubs and the task list)

| Importer | Imports | Added by | Loose at creation | Left out until the adder |
| --- | --- | --- | --- | --- |
| `computed_table` (T07) | `cohorts` (T33) | T34 | `Computed.retention`, `Computed.installs`, `Computed.contrasts` | none |
| `computed_table` (T07) | `events` (T26) | T27 | `Computed.relations`, `Computed.candidates`, `Computed.coverage` | none |
| `computed_table` (T07) | `lifecycle` (T31) | T32 | `Computed.lifecycle` | none |
| `computed_table` (T07) | `premise` (T17) | T17 | `Computed.premise` | none |
| `computed_table` (T07) | `rank` (T13) | T14 | `Computed.ranges` | `total_ranges (result)` |
| `computed_table` (T07) | `readers/changelog` (T26) | T27 | `Computed.events` | none |
| `diagnose` (T10) | `premise` (T17) | T17 | `prepare(premise)` | none |
| `gates` (T07) | `hypotheses` (T15) | T15 | `EventGate.rivals`, `EventGate.fits` | none |
| `gates` (T07) | `rank` (T13) | T14 | `RangeView.position`, `RangeView.base_position` | none |
| `gates` (T07) | `readers/changelog` (T26) | T27 | `compute_gates(events)` | none |
| `hypotheses` (T15) | `readers/changelog` (T26) | T28 | `cause_kind_of(event)`, `admits_instrumentation(event)` | `fits_of_event(event)`, `rivals(event, events)` |
| `quality` (T05) | `readers/changelog` (T26) | T27 | `run_checks(changelog)` | none |
| `quality` (T05) | `readers/players` (T31) | T32 | `run_checks(players)` | none |
| `quality` (T05) | `readers/retention` (T33) | T34 | `run_checks(retention)` | none |
| `report` (T09) | `draft` (T16) | T24 | `Diagnosis.closed`, `Diagnosis.kept`, `Diagnosis.dropped` | none |
| `tables` (T08) | `draft` (T16) | T24 | `mapping_block(closed)` | `fit_line(sentence)`, `support_line(sentence)`, `not_supported(dropped)` |

`Added by` is the earliest editor that can add the import; a later editor of the same module may add it instead, when the function that uses it is completed there. The last two columns list the fields, parameters and functions of the stub whose annotations mention a name of the imported module, split by whether the task text of the importer's creator names them (item 3 of section 10.3). The generator made the split from that text.

### 10.3 What a creator writes

1. **The stub is the final shape.** Names, field names and their order, signatures, constants and the texts of section 8 are the stub's from the task that creates the module on. A later task adds to a module; it does not rename, reorder or retype what an earlier task wrote, except the loose types of item 3.
2. **A body is complete for the inputs that exist.** A function whose full behaviour needs an input that a later task adds does the case it can see and the empty case for the rest; nothing committed raises `NotImplementedError`. Where the line falls: `computed_table.facts` writes the families whose field of `Computed` is not empty; `quality.run_checks` gives `not_checkable` for an input it is not given; `gates.gate_facts` returns no entry while there is no logged event, so `diagnose` appends the `gate` family from its first task on and no later task edits that line; the functions of `tables` return no lines for an absent family, and `report` writes a section only when it has something to put in it.
3. **Late types: loose, or left out.** A creator cannot import a module that comes later, so a name of the stub whose type needs one (the last two columns of section 10.2) is written in one of two ways, by what the task text of the creator says:
   - **Named by that text** (`Loose at creation`): written at creation with the stub's position and default and the loosest annotation that lets its body type-check without the import: `object`, `object | None`, `tuple[object, ...]`, or, where the body reads attributes of the value, a small local read-only `Protocol` (`hypotheses.cause_kind_of(event)` reads the event's `kind` and `text`). The task of the `Added by` column puts the stub's type in its place, adds the import, deletes the `Protocol` and changes nothing else about the name. Examples: `quality.run_checks(header, windows, breakdown, *, retention=None, changelog=None, players=None)` (T05: an input that is `None` gives `not_checkable`); `gates.compute_gates(ledger, *, header, events, has_brief)` with `events: tuple[object, ...]` (T07); `diagnose.prepare(request, premise=None)` with `premise: object | None` (T10); every field of `computed_table.Computed` that a later family fills (T07: those fields exist from the start, with the stub's default, so that `facts` and the callers need no later change).
   - **Not named** (`Left out until the adder`): left out. Nothing before the adder passes, reads or constructs it: `computed_table.total_ranges`, `hypotheses.fits_of_event` and `rivals`, `tables.fit_line`, `support_line` and `not_supported`. The adder writes it in its stub position with the stub's default.
4. **The tasks that touch one module are in a chain.** The creator, then each editor, depends directly or through others on the one before it (checked on the task list: 18 modules have more than one task; the longest chains, `gates` and `tables`, have nine). An editing task starts from the text its predecessor left and keeps it.
5. **Imports that only a body needs** are not in the stubs. The task that writes the body adds them, under one rule: no cycle. A module of a lower import layer is always safe. The planned exceptions are the modules that compose the others: `verify` imports the six `verify_*` modules and `draft`; `diagnose` imports `verify`, `draft` and the compute modules it calls; `cli` imports `report`. The stub graph with these edges added has no cycle (section 13); any other body import is the writer's to check.

## 11. Differences from the committed text and from the notes

### 11.1 Refinements of the committed contract and design

Each follows a decision of the plan (the `spec_refinements` of the task list) and wins over the committed text (section 0.1).

| # | The committed text | Here |
| --- | --- | --- |
| 1 | design 12: the example sentences that pass after steps 4, 5, 6 and 7 number 66, 29, 5 and 65 of the 165 | 65, 30, 5 and 65 (65 at the cut line, 95 after step 5, 100 after step 6, 165 at the end): #18 (the counted sentence of D2) holds only when the players tie-out is checkable, so it passes at step 6; #151 (the last Fail of the `D16, free text` row, which declares ev5) needs the change log and the gate of step 5 |
| 2 | design 8: the gates check holds D7, D8, D17 and D18 | `report.missing_blockers` holds D17, a rule about the final text and not about a sentence; `verify_gates` holds D7, D8 and D18 (section 6.3) |
| 3 | design 11: one parametrized test per row of contract 8 | one parametrized test over all rows, the rows in per-theme JSON files; it asserts the problem code and the whole Fail phrase (section 6.3) |
| 4 | design 12, step 3: `looks` m 4, k 2 and the iOS onset from the command | the command prints m 2, k 1 at step 3 (no scope series before the log of step 5); a test that hands a scope list to the rank function reaches m 4, k 2 and the iOS onset 2026-11-23; with the log, step 5 prints m 4, k 2 |
| 5 | design 12, step 5: the ev5 gate line is asserted on file set A | on set A line 1 also names the players tie-out, line 6 reads `cannot_say (retention was not read)` and line 7 `cannot_say (new players were not read)`; the contract's own seven lines are pinned on sets B and C at step 7 (section 7.5) |
| 6 | contract 3.4, row `gate`: the relations state comes third in the order of `gate.state` | it comes first, because the contract's own ratio fixture needs it (section 7.3) |
| 7 | contract 3.4, `parameters`: every parameter of contract 5 and the registered lists, without saying which rows or in which order | 20 entries: the 14 single-value rows in the order of the table, then the six lists (section 3.8) |
| 8 | contract 2.2, 3.6 and 4.8: silent on a `retention.*` or `players.*` key without its file, on a flag for `basis`, and on the module that checks the ledger limit | the key is accepted and unused; `basis: day_vs_week_earlier` is a header key and has no flag; `diagnose.prepare` checks the 400,000 characters and stops with a Question (sections 2.3 and 3.2) |
| 9 | contract 9.5 and 10: the codes and clearing inputs of the 23 blockers, no printed text; no layout for the two files | the texts and the layouts are the plan's proposals, each pinned by one expected string (sections 7.6, 8 and 9; section 12, items 2 to 4) |
| 10 | design 3: `quotes.py` copies slice 1's quote functions, `scrubbed` and `sentences_holding` among them | seven definitions are kept: the five names `quote_in`, `_normalise`, `object_schema`, `TEXT_SCHEMA` and `MIN_QUOTE_CHARS`, and the two tables `_STRAIGHT` and `_EMPHASIS` that `_normalise` reads; a copy's header names the slice 1 file and a hash for each kept definition; no merge commit is named |
| 11 | design 9: a table of 32 modules, with the printed tables in `report.py` | 37 modules (`parameters`, `tables`, `__init__`, `__main__` and `readers/__init__` are added); `tables.py` holds the tables code prints and `report.py` the Markdown and JSON; `inputs.py` returns tables and parsed facts only and `diagnose.py` does the typed reading |

### 11.2 The stubs against the writers' notes

The stubs win (section 0.1). The notes are the `writer_notes` of the task list and the grounding notes it was made from. Each row is known; a writer who finds another says so in the result of the task.

| # | The notes | The stubs and this file | Tasks |
| --- | --- | --- | --- |
| 1 | `compute_gates(ledger, header=, checks=, events=, has_brief=)` | no `checks`: the function reads the seven `check` entries from the ledger | T07, T27, T28 |
| 2 | `quotes.py` keeps `sentences_holding` and `scrubbed` | dropped (slice 1 reads them only in its counts path); seven definitions kept (the five names and the two tables `_normalise` reads) | T17 |
| 3 | `Blocker(code, text, clears_with, where)`; the JSON key is `clears_with` | the field and the key are `clears` | T07, T09, T12 |
| 4 | status words `ok`, `dropped`, `questions` | `ok`, `trimmed`, `needs_answers`: slice 1's `Status` words (exit 1 is `trimmed`, exit 5 `needs_answers`) | T09, T10, T25 |
| 5 | the replay file is `{format, calls}` | slice 1's reader refuses a file without `"origin": "hand-written"`: the file is `{format, origin, calls}` (section 5.5); `Diagnosis.replay_origin` and the JSON key `replay_origin` carry it | T25, T36 |
| 6 | `RangeView(position, n, p_min, base_window_unusual)` | one field more, `base_position`: line 2 of the gate line prints the base window's own rank | T14, T28 |
| 7 | the first parameter of `decompose.analyse` is `breakdown` (the note of T06 also writes `data` for `movement` and `additive_splits`) | `data` in all of them | T06, T11 |
| 8 | `diagnosis.json` is ASCII, as slice 1's (the copy base) | `ensure_ascii=False`, as the location grammar and the notes of T03 and T09 say (section 9.3) | T09 |
| 9 | `partial_window` is live only when the header has `data_through` | it also fails on `as_of` alone, and is `passed` only with `data_through` (section 3.7) | T05 |
| 10 | the skeleton has 8 import layers | 10, from the stubs after the two corrections of the cross-check (section 10); the task list has 32 build layers | none |
| 11 | the skeleton's imports are final | 16 of them are written after the importer's creation (section 10.2) | the creators of the table |
| 12 | `premise_state` is `none`, `no brief` or `read`; what `none` means for a brief with `--no-model` is open | read from the ledger and `has_brief`: `no brief`, else `read` when `premise` entries exist, else `none` (section 4.1) | T07, T17, T25 |
| 13 | `prepare` is called once; the premise call is placed "after `prepare()`" | `run_diagnosis` calls `prepare` twice when a premise is requested, and the premise call comes after every table has been read (section 4.2) | T10, T25 |
| 14 | the report of an exit-5 run holds the Questions | it holds Inputs, Mapping, Questions, Parameters and Provenance and no Not shown: `gates` is `None`, so no blocker exists to print (section 4.3) | T10, T24 |
| 15 | `--no-model` with `--replay` is "contradictory" | exit 2, before anything is read (section 1.3) | T10, T25 |
| 16 | the players' metric is named in words | `lifecycle.METRIC` is the constant, `Active players in the window` | T31 |

## 12. Defaults for the owner

The committed contract and design are silent on each point below. This file takes the default shown; a writer follows it. A different choice is one edit in the place named and one visible change in the test that pins it, because the plan pins each text by one expected string. Items 1 and 5 are the two the owner may still want to change.

1. **The two `gate.state` texts that print `(9.1)`.** The contract writes `closed: the cause kind <k> has no product test (9.1)` and `closed: the campaign has no product test (9.1)` and pins them in its own gate lines; `(9.1)` is the design's section of the cause table. Section 0.2, rule 2, forbids a committed text to cite a section number. Default: both are printed exactly as the contract writes them. Once the design is deleted the number points at nothing; dropping ` (9.1)` from both texts, from the contract's fixtures and from the tests that pin them (T28, T35) is one edit in `hypotheses.py` or `gates.py` and one in each test.
2. **The 23 blocker texts** (section 7.6): `gates.TABLE_NOT_SHOWN` holds the text with its `<placeholders>` and the contract's clearing input; the printed line is `- <code>: <text> Clears with: <input>.` (`tables.blocker_line`). The contract gives the code, the condition and the clearing input only.
3. **The layout of `diagnosis.md`** (section 9.1): the headline and its two lines (`- status:`, `- run:`) with the four words of the run kinds; the order and the titles of the sections (the design's); the line of an input, of a sentence and of a cited entry (cut at 300 characters, "..." appended); the lines of Not supported and of Provenance; the rule that a section is written only when it has something to put in it.
4. **The layout of `diagnosis.json`** (section 9.3): the keys and their order, a `Fraction` as the string `n/d`, `ensure_ascii=False`, the shape of `gates`, `verification` and `attempts`, the raw answers kept verbatim, `null` for what is unknown.
5. **The words of the gate** (section 7): the order of the six `gate.state` forms (the owner's question on it is open: the contract's row with relations first is the plan's recommendation); the reasons after `closed at condition <n>:`; the clause of `gate.rival` and the forms `acquisition: not computed` and `acquisition: not read`; the reading printed on each of the seven lines of a gate line; the generalised final line 7.
6. **The words of entries the contract leaves open** (section 3.9): `window.dates`, `event.description`, `coverage.first_date`, the premise entries, `split.cuts`, `split.reversal`, `range.onset_days`, `candidates.n_days_at_least`, `retention.definition` and the others of that table.
7. **The funnel family is withheld with the others.** Contract 3.6 names the case's eight families; a funnel headline is a ninth. A failed check withholds the `funnel` entries as it withholds the others (`quality.WITHHOLDS`, section 3.6).
8. **Ids, labels, order and limits** (sections 3.1, 3.2 and 3.5): location values are written with `ensure_ascii=False`; the remainder after the top segments is `dimension=(other)`, and for the crossed split `seg="(other)"` with `dim="(crossed)"`; the label of an entry is the seven parts of section 3.5; the order inside a family is that of section 3.2; the ledger limit is checked by `diagnose.prepare`.
9. **Refusal phrases and the header grammar** (sections 2.1 to 2.3): the reason phrases of the readers, the header line grammar, the form of an unknown, repeated or out-of-set header key, the words of the Questions for a missing key, and the forms `data_through` takes.
10. **Stopped runs** (section 4.3) **and the second `prepare`** (section 4.2): a report of exit 5 has no Not shown; the files are read again by the second `prepare`; a ledger that the premise's seven entries push over the limit is a Question as well; `--no-model` with a brief reads the brief and computes no premise.
11. **Flags and stderr** (section 1): `--no-model` with `--replay` is exit 2; `--header` is optional when the brief starts with header lines, and a Word brief needs it; there is no flag for `max_repairs` and none for `basis`; `--model` is ignored with `--replay`; the forms of stderr and of `--help`.
12. **The texts of the seven checks** (section 3.7): the `checkable with` input and the `not_checkable` reason of each, the reason a `failed` check gives (it names the dates), the reading of `partial_window` for a retention headline.
13. **The premise** (section 5.1): the model call comes after every input has been read, so that a refused input never costs a call; a quote that is not found in one brief entry, or is shorter than 8 characters, is replaced by the empty string with no Problem and no repair; the rules by which the quotes are read (the first figure at its own decimals, the direction words, whole-word names).
14. **The `expect` object** (section 6.1): `relation` is `inside_range` for `rollback` and `pause` and `none` otherwise; `outside_range` is in the enum and no support line reads it; a value that no line reads is `none`; `expect` is `None` when its six strings are all `none`.
15. **Where each rule is checked and how a message starts** (section 6.3): the table of modules; the per-section caps are `draft.check_sizes` problems with code `SCHEMA`; a message begins with the reason words of its Fail phrase and never with its code; each rule gives a sentence at most 20 problem lines (`draft.MAX_PROBLEM_LINES`).

## 13. How the stubs were checked

### 13.1 Commands and results

Run from `contract/` with the tools of the check environment: Python 3.12, mypy, ruff, `analyst_iv` installed from slice 1's folder, Referee absent, no network. Each command was run on the stubs as they stand and gave the result shown; the results are those of the last full run, and the generator of this file read them from its record.

(spliced from the record of the run)

Environment: Python 3.12.13; mypy 2.4.1 (compiled: yes); ruff 0.17.6.

| # | Command (from `contract/`) | What it shows | Result |
| --- | --- | --- | --- |
| 1 | `../contract-venv/bin/python -m compileall -q src` | every stub is valid Python 3.12 | exit 0, no output |
| 2 | `../contract-venv/bin/ruff check .` | style, import order and the line length of 100 | All checks passed! |
| 3 | `../contract-venv/bin/ruff format --check .` | formatting | 41 files already formatted |
| 4 | `../contract-venv/bin/python check_contract.py` | every module imports with referee, numpy, scipy, yaml and anthropic set to None; every annotation of a public name resolves; every public name has a docstring; dataclasses are frozen and keyword-only; only the nine slice 1 modules are reached; no docstring or comment cites a section or a task | 37 modules imported, 201 public classes and functions checked |
| 5 | `../contract-venv/bin/mypy src flow_check.py` | strict typing of the stubs and of the typed pipeline sketch: the output of each stage is what the next one takes | Success: no issues found in 38 source files |
| 6 | `../contract-venv/bin/python check_layers.py ../final.json` | the import graph of the stubs has no cycle; its layers; the imports that the task list makes a creator unable to write | 37 modules, 91 imports among them, 10 layers; 16 imports are added by a modifying task after the imported module exists |
| 7 | `../contract-venv/bin/python -I ../contract-work/check_constants.py` | the data of the stubs equals the lists read from the committed contract (parameters, checks, sections, fields, registered lists, families and stats, classes, cause table, predictions, actions, conditions, blockers) | 353 comparisons ok, 0 failures |
| 8 | `python3 ../tools/check_final.py ../final.json --contract` | every stub of the package is named by a task of the final task list (every `src/analyst_iv_diagnose/*.py` of a task's source files has a stub) | 39 tasks in 32 layers; estimated 10,819 source lines (8,064 before the cut line, 75%) and 20,174 test lines; tasks per step: 1:11, 2:2, 3:2, 4:11, 5:5, 6:2, 7:4, 8:2; 0 errors, 0 warnings |

Each check passes on the stubs. To show that a check can fail, each defect below was put into a copy of the stubs, one at a time, and the check named was run on the copy:

| Defect put into a copy of the stubs | Check that must fail | Result |
| --- | --- | --- |
| compute_gates takes a `checks` parameter again (the cross-check's first correction undone) | `../contract-venv/bin/mypy src flow_check.py` | exit 1: flow_check.py:264: error: Missing named argument "checks" for "compute_gates"  [call-arg] (caught) |
| a stub imports numpy | `../contract-venv/bin/python check_contract.py` | exit 1: PROBLEM analyst_iv_diagnose/figures.py:8: imports numpy (caught) |
| a docstring cites a section of the contract | `../contract-venv/bin/python check_contract.py` | exit 1: PROBLEM analyst_iv_diagnose/header.py:1: cites a section number or a task id (caught) |
| a stub imports a module of a higher layer (an import cycle) | `../contract-venv/bin/python check_layers.py ../final.json` | exit 1: PROBLEM import cycle: report -> draft -> header -> report (caught) |
| a registered constant changes (`n_min` is 5 in the stub, 4 in the contract) | `../contract-venv/bin/python -I ../contract-work/check_constants.py` | exit 1: FAIL parameter n_min value is its text (caught) |

The generator that wrote this file compared each spliced block with its source before writing: the constants of the stubs with the lists parsed from the committed contract, every fixed text of section 8 found verbatim in the committed contract, the gate line of section 7.5 copied from it, and the module map with the task list. It stops on a placeholder left in the text, on a decisions label or a note id printed, and on a size written without "estimate".

### 13.2 What is not verified

- **Function bodies.** Every body raises `NotImplementedError`: the checks prove names, types, signatures, imports and the data of the tables, not behaviour. The values in the spliced tables are compared with the committed contract and with the stubs, and have not been executed against an implementation.
- **Body-only imports.** The stub graph is acyclic and the planned composing imports (section 10.3, item 5) add no cycle; every other import a body will need is the writer's to check.
- **The typed pipeline sketch** (`flow_check.py`) passes placeholder arguments where a real value needs a run: mypy proves that the output of each stage is what the next one takes, not what the values are.
- **Slice 1.** Only the nine modules named in section 0.2 are imported, and they load with `referee`, `numpy`, `scipy`, `yaml` and `anthropic` set to `None`. Referee is absent from the check environment, so a slice 1 module that needs it cannot be imported there; none of the nine does.
- **The model.** No call, no key and no network were used. The live path is exercised by no check.

## 14. Amendments of the re-base onto main's slice 1 (they win over everything above)

This file and the stubs were written against a heavy slice 1 that is not on main. Main's slice 1 is
the light one (12 modules). The re-base (`rebase/RULES.md`, `rebase/REV8.md`) changed what slice 2
imports and owns. Where a line above says otherwise, this section wins. T00 to T17 are built: where
a stub of one of their modules differs from the built file, the built file wins (read it, never the stub).

1. **Imports from `analyst_iv` (section 0.2, rule 1; section 13.2).** Slice 2 imports nine names and no
   others: `analyst_iv.__version__`, and from `analyst_iv.proposers`: `AnthropicProposer`,
   `DEFAULT_MODEL`, `Proposer`, `ProposerError`, `ReplayProposer`, `Request`, `Response`, `text_block`.
   The tool `check_imports.py` refuses any other.
2. **Eight modules are slice 2's own** (seven of them derived from slice 1's plan tree, quoted whole with an origin
   header): `analyst_iv_diagnose.errors`, `vocab`, `ledger`, `fence`, `problems`, `repair`,
   `readers.text`, `readers.docx` (new, no origin header). Every `analyst_iv.<one of these>` above reads
   `analyst_iv_diagnose.<same>`: `repair.DEFAULT_MAX_REPAIRS` (sections 1.2, 5.3), `repair` and
   `repair.run_with_repairs` (1.6, 5.2), `readers.text` and `readers.text.clean_text` (2.1, 2.3),
   `ledger.build_ledger` (2.1), `errors.InputError` (2.2), `fence.DATA_HANDLING` (5.2), `problems.Problem` (6.3).
3. **The model layer is main's `Proposer` with slice 2's own repair loop.** The two model calls are the
   stages `"mapping"` (the premise; section 5.1 and the task name `map` above read `mapping`) and
   `"draft"`. `Request` is a frozen keyword-only dataclass: `Request(stage="draft", system=..., content=..., schema=...)`
   (not `task=`). `Response(text=..., model=...)` has no usage and no token count. A repair round is the
   same request with one more content block (`text_block(feedback_block(previous_text, lines))`),
   not a `feedback` argument. `run_with_repairs(request, proposer, *, parse, check, max_repairs, on_attempt)`
   is slice 2's own function (`repair.py`); it returns `RepairResult(parsed, problems, log)`: the parsed answer, the problems left after the last attempt, and the `AttemptLog`.
4. **The replay file (section 5.5) is main's format**: a JSON object of lists per stage,
   `{"mapping": [answer, ...], "draft": [answer, ...]}`, read by `ReplayProposer.from_file`. There is no
   `format`, no `origin`, no `calls`; the keys of a replay file are a subset of `{"mapping", "draft"}`.
   `replay_origin` is the string `hand-written`, set by the command when `--replay` is given: an assertion
   of the command, not a fact the file carries. `--replay` is given once (main's reader takes one file).
5. **`--model` defaults to `analyst_iv.proposers.DEFAULT_MODEL`; the live proposer is
   `AnthropicProposer(model=args.model)`**, built only when no `--replay` is given and never in a test.
   `ProposerError` is exit 4 in slice 2's exit table.
6. **No usage, no token count, no call count of the SDK** anywhere (design: at most 6 calls of `propose()`
   per run; that bounds calls, not HTTP requests).
7. **No copy marker, no hash.** A file derived from slice 1's plan tree starts with the `# Origin:` header
   of `rebase/RULES.md` (c) and is quoted whole by a file block; `copies` is empty for every task.
   Derived files that remain to be written (T18 to T38) are produced from the heavy tree
   `base/analyst-iv/src/analyst_iv/<file>` by `tools/repoint.py --siblings`, then the header, then `check_headers.py`.
8. **The Word reader is light** (zipfile and defusedxml; no python-docx, no lxml): it refuses tracked
   changes, and text marked hidden directly on a run or a paragraph mark (`w:vanish`, `w:specVanish`,
   `w:webHidden`); text hidden through a style, white or tiny text and the text of a text box inside a
   paragraph are not looked for and may be read; headers, footers, comments, equations and pictures are
   not read; a tab or a line break reads as a space, a non-breaking hyphen as a hyphen, and a content
   control is read through (the second fix run, group F12).
9. **The counts of section 8 come from the tables, not from the sentence that states them.** Contract
   section 1 and the design count 169 printed cells, 4 repeated cells and 165 sentences run. The
   tables of section 8 give 170 cells that carry text (168 sentence cells and the two report texts of
   D17), 5 cells that repeat the sentence, fields and cites of another cell (D15 Pass 1 of D8
   Pass 1; D18 Pass 1 and Fail 1 of the two premise-agreement cells; the Quantifier Fails 2 and 3 of
   the D10 reversal Fails) and so 164 sentences run (163 distinct printed sentences and the D8 Pass
   on a `within` series, which prints no text of its own). The 487 forms of the each-form test are
   the 492 listed forms less the five coincidence forms. Tasks count from the data files they
   write and say so; a count of the contract that a table does not reproduce is a finding for the owner
   (the plan's list of open questions), not a reason to add or drop a row.
10. **Built by T25 (the cut line); where a line above or a stub says otherwise, the built file wins.**
    (a) `run_diagnosis(..., on_attempt)` takes `Callable[[str], None]` and is given one progress line per
    attempt, `<stage> attempt <n>: <k> problem(s) to repair` or `... no problems`, the line Provenance prints
    (not a `Callable[[Attempt], None]`). (b) `Request` has no `max_repairs`: `run_draft` and `run_premise` take
    it as a keyword, and `build_request` takes three arguments (ledger, gates, closed). (c) `drop_failed` drops
    in one round; the repeat-until-clean loop is in `run_draft`, together with `conditions_on_kept_set(kept, gates)`,
    because a conclusion may cite only entries that its body cites, so dropping a body sentence can fail a
    conclusion in the next round; a round that finds problems and can drop nothing is a `RuntimeError`.
    (d) `DiagnoseResult.status` is `ok`, `trimmed` (a sentence was dropped; exit 1) or `needs_answers`.
    (e) `run_diagnosis` asks the model: the premise step when a brief is given and no question stopped the
    run, then the draft step. (The writer also listed `--replay` as one file and the stage name `mapping` as
    changes; items 3 and 4 above already say both.)
11. **Decided after the review of T18 to T25 (binding for the later tasks).** (a) The phrase `K of M looks
    exceeded` is allowed when the sentence cites `looks.k` and `looks.m` of the declared series; it needs no
    `range` entry (the D19 Pass row wins over the D8 range-phrase rule for this phrase alone); T36 changes
    `verify_gates.py` and adds the D19 Pass row. (b) A `reasons` sentence has the text shape
    `<subject> is one hypothesis for <object>.` and `verify_reasons` refuses any other text (D15). (c) The final-text
    check of `run_diagnosis` holds `tables.free_text_notice()` as well as the blocker lines when a kept sentence has
    kind `acts` (T28 wires it; a text that lost it is exit 3). (d) At the cut line D10, D13 (the singling-out
    words, the absence form, and `the only` outside the D5 enumeration) and D19 have no code, and
    `verification.rules` still lists D1 to D19 (the plan's choice, not 9.3's: owner question Q17); the rules get code in T26 to T36. (e) The
    word lists of 8.4 are closed lists by design: the classes the review found to pass are in
    `work/final_report_notes.md` ("Known passes found by the review of T18 to T25") for the owner to add to 8.8
    or to widen.

12. **Built by T26 (change log, relations, candidates, chance count, coverage).** (a) `events.candidates` takes the relations as a fourth argument, `candidates(events, windows, onsets, found)`: `n_window_scope` counts the events whose own scope moved with the net change, which is `scope_moved` of the event's relation (stub, `flow_check.py` and the table of the module flow follow). (b) `relation.installs_lag` is computed in `relations()` from a mapping `installs` of the series name to its `OnsetResult` (the onset minus the installs' onset, in days, `None` unless both are dates), so the later installs task (T34) edits nothing in `events.py`. (c) The change-log reader refuses two more things than 2.2 lists: a column that is not one of `start`, `end`, `kind`, `scope`, `rollout_share`, `text` (a misspelt `end` would make every event a point event) and an event with no name (`has no name; write the event's name, or <name>: <description>`). (d) `relation.onset_series` is the series name (`all`, `platform=iOS`) or, for a scope of two dimensions or more, `all (the scope names more than one dimension, so the total is read)` (3.9). The gaps that remain are in `status/T26.result.json` (`unverified`) and in `work/final_report_notes.md`.
13. **Built by T27 (the log in the pipeline).** (a) `gates.Gates.events` is no longer always `()`: it holds one `EventGate` per logged event, state `not read`, `open` false, with no conditions, rivals, fits or unread checks (`gates._unread_gate`), because the 11 rule rows with a typed event need the closed set of events of a draft; the gate task (T28) replaces `_unread_gate` with the real gates and the log blockers (`_log_blockers`) stay as they are. (b) `computed_table._SHARES` now holds `(relation, scope_share)` besides `(split, share_of_change)`: a relation's scope share under its floor is an entry with no text and the events table prints `withheld`, so no blocker or sentence can cite a number the floor hides. The other deviations of T27 from its task (the ids after the first scope-series range shift when a log is given; the events table has two lag columns, 14 columns in all; the ramp blocker reads the relation's `in_window`) and its gaps are in `status/T27.result.json` (`deviations_from_task`, `unverified`) and in `work/final_report_notes.md`.
14. **Built by T28 (the gate of each event).** (a) `gates.EventGate.line` is the prompt-safe one-liner `<ev> (<event kind>): gate.state <state>[; a product action only after condition 7 is met]`, written in code's own words; it is the only gate text that `statement()` puts into the draft request. The printed gate line, which holds the log's words, is `tables.gate_line(gates, ev, final=...)` alone and escapes them; so `EventGate.line` is no longer "the same lines joined by `\n`" (4.x, 9.4). `EventGate` gains the defaulted fields `kind`, `name`, `scope` and `rival`. Reason: no word of the log may reach the prompt outside a fence (T16's rule). (b) `hypotheses.fit` for an event reads the event's relation entries (`scope_moved`, `scope_share`, `scope_share_base`); with no relation entry the fit is `cannot_say`, with the share phrase. (c) **The notice.** The final text must hold `tables.free_text_notice()`, and the report prints it beside the sentence, for a kept sentence whose `action` is `product_action`, not for every sentence of kind `acts` as 4.x says. This follows D17 ("the notice beside each free-text action"). The writer's reason, that every recommendation has kind `acts`, is not what the code does: nothing ties the kind to the action (`verify_binding.KIND_RULES` is read by no check, and `tests/test_end_to_end.py::test_an_acts_sentence_of_another_action_needs_no_notice` builds its case from a `provide_data` sentence given kind `acts`, which the run accepts although 3.x says `acts` takes `product_action` only). Keying the notice on the action covers a free-text action written under any kind. Open for the critique: refuse kind `acts` with another action and a `product_action` under another kind; the test above would then need another recipe. (d) `hypotheses` imports `Event` from `readers.changelog` (the local `_Event` protocol is gone). (e) New public names that the later tasks read: `gates.CONDITION_TEXTS`, `gates.product_test_state`, `gates.rival_name`; `hypotheses.distinguishing`, `fits_of_event`, `rivals`, `relation_of`, `fit_words`, `fit_reading`, `pauses`; `tables.gate_line`, `named_cause_row`, `free_text_notice`. The gaps that remain are in `status/T28.result.json` (`unverified`) and in `work/final_report_notes.md`.
15. **Built by T29 (reasons, free-text actions, the order rule) and T30 (event frames).** (a) `verify_reasons.conditions_on_kept_set` (the stub that returned `()`) is deleted with its import and its call in `verify.run_draft`: conditions 5 and 7 are part of `check_reasons`, which `run_draft` re-runs on the kept set after every drop, so the hook that item 14 left open is settled. (b) `draft.ACT_MARKERS` is a tuple of the 32 relative and purpose markers of D16 free text; the check, the system prompt and the forms test read that one list. The check refuses a marker in every clause of a free-text action, not only the first (stricter than 8.6, which names the first; every contract example still passes). (c) `tables.data_needs_line(check, *, k_weeks=K_WEEKS)` writes the two data-needs lines of 9.6 from the typed check; `report.py` prints them before the gate line of an open event's `run_check`. (d) `verify_reasons.check_reasons` now judges `run_check` and `product_action` as well: gate open, gate cites, cause kind, the two shapes, conditions 5, 6 and 7, the installs statement, the free-text clauses and the markers; and D13 for every sentence that declares an event with a relation entry in the ledger: it cites one relation entry. Condition 7 holds when a kept `investigate` sentence of the rival's cause kind, for the event's segment, reads one of the rival's registered sources (matched by kind, segment and source, not by event); any kept `investigate` sentence counts as earlier because recommendations print in action order. For a closed event only the line derived from its state is reported. (e) `verify_gates` range-gates a sentence that writes F3 (`precedes the onset of`) or F4 (`is one of N listed events`) with the label `event frame`. (f) `tests/test_each_form.py` runs `check_claims` and `check_reasons` on the last sentence of a record (a frame may hold a shared `context` that a record overrides); `tests/test_end_to_end.drafted` takes `*sentences`. The D8 `premise cause_event` part of T29's task entry is not built: nothing in 8.5, 8.6 or 9.4 needs it. (g) T30: `WORD_CLASSES['share_coincidence']` holds 12 forms (the 7 of D9 and `coincides with`, `coincide with`, `is consistent with`, `is one of`, `precedes`); the five stand in kind `accounts` with a split or inside the registered frame phrases of an event sentence (8.4). (h) T30, check 2: `at least` right after `filter names` is read away before D4 judges the hedge, and the N before `days after the onset of` is read as -N (the magnitude of the negative lag), the two places where an F4 or F6 frame writes a figure other than the one its entry holds (8.2, 8.3). (i) T30, `verify_binding` and `verify_claims`: a sentence of kind `describes` or `coincides` that declares an event, cites an `event` entry or writes an event's name is read frame by frame: the name (`The` and the kind's noun may stand before it, `A` and `An` may not), at most one apposition of the event's own words, then frames F1 to F4 and F6 joined by `and`, a comma or a semicolon; problem lines start `D13 frame:`, `D13 frame apposition`, `D13 frame F3`, `D13 frame F6`, `D13 frame slot`, `D13 frame day`, `D13 not in window`, `D13 installs clause`; `D13 singling-out word`, `D13 absence form` and `D13 frame word in kind ...` come from the claims check. The installs statement's slots and F5 are left to T34 and T36. (j) **Found at the gate and repaired.** A sentence that cites an event entry is now about an event, so `tests/test_table_72.py` leaves out the D13 problems of its placeholder sentence (the table asks only which cells take which entries), and `verify_binding._events` reads an event description with fewer than two fields (an empty date) instead of raising `IndexError`. T30's section quotes `test_table_72.py` and `verify_figures.py` whole. (k) **Counts.** T29 adds 7 of its 8 example rows: the eighth cites the installs entries or the retention contrast, which are read from T34 and T35 on, so the task that first reads what it cites adds it. Examples passing: 83 after T29, 94 after T30; the totals of T34 and T35 (108, 134) and of T36 (165) stand. The gaps that remain are in `status/T29.result.json` and `status/T30.result.json` (`unverified`) and in `work/final_report_notes.md`.
16. **Built by T31 (players reader and lifecycle flows).** (a) `readers.players.read_players` refuses a fourth thing that 2.2 does not list: a `player_id` with two different `first_seen` dates, as `<file>: row <n>, column first_seen: <value> is not <first>, the first_seen of <player_id> in an earlier row` (the row of the later one). Reason: the flows read one `first_seen` per player, and a reader that kept the last would make `new`, `resurrected` and the identities depend on the order of the rows; the reader must not guess. The case has none (65,207 players, 0 conflicts). The row stands in the players refusals of 2.2 above (a change to the committed contract's text that the plan carries; the owner decides whether the contract's next revision lists it). (b) No stub signature changes: `Players`, `read_players`, `METRIC`, `Transition`, `lifecycle_offered` and `transitions` are the stub's. (c) `new_change_pct` (-37.72 on the case's day pair) is not a field of `Transition`; T32 computes it from the two transitions' `new` counts and prints it as the lifecycle entry's statistic. (d) Nothing calls the reader or the flows from the pipeline yet; T32 wires them (the relay has its notes: offer check first, `Computed.lifecycle`, the tie-out).
17. **Built by T32 (lifecycle in the pipeline).** (a) `Computed.lifecycle` is `tuple[Transition, Transition] | None` (W1 then W0); `lifecycle` leaves `computed_table.NOT_YET` and has a writer in `_WRITERS` (one row of the parametrized NOT_YET test goes with it); `quality.run_checks(players=)` takes `Players | None`. (b) `players_tie_out` is real: `passed`, `failed` or `not_checkable`; a failure withholds the family `lifecycle` with action `fix_tracking`; its reasons are `no players file was given` (`quality.NO_PLAYERS_FILE`), `no breakdown was given`, `the breakdown is not a count of players`, `the breakdown has no (total) row`, `the players file holds no period of the breakdown`, `<period>: the players file counts N and the breakdown M` and `K periods differ; first: <period>: ...`; a week is the union of its days and only periods whose every day the file holds are compared. (c) `--players` is read: its help text is `CSV: player_id,date,first_seen, one row for each player and active day; read for the lifecycle of the players (new, retained, resurrected, churned) and the players tie-out`. (d) `tables.lifecycle_table` and the report section `Lifecycle` print the flows (rows by statistic; columns current against base and base against the window before it) between Funnel and What coincides; the metric key of the lifecycle entries is `lifecycle.METRIC` (`Active players in the window`). (e) Blockers: `lifecycle_basis` is raised whenever a players file was read (the tie-out reason is not `no players file was given`) on a basis that offers no lifecycle, also when the tie-out failed or could not compare; `identities_failed` when an entry `identities` reads no and is not withheld. (f) `hypotheses.fit('new_players_move_with_movement')` reads `lifecycle W1 all new_change_pct` and the headline's `movement W1 all change_pct`: `fits` when both have the same sign and the change is at least the move floor, `does_not_fit` when the signs differ, `cannot_say` under the floor (`UNDER_MOVE_FLOOR`) and `NEW_PLAYERS_NOT_READ` when an entry is missing or the scope is not `all`. (g) `verify_claims.WORD_CLASSES['retention_lifecycle']` holds 15 forms (hazard, survival, churn faster, lifetime, left the game, players left, quit, lost for good, gone for good, abandoned, individual players, individual users, final, settled, locked), rule D19, read only in a sentence that cites a lifecycle entry, plus the faults `retention word` and `churn without the check` (`churn` or `churned` needs the late-arriving data check among the cited checks); the retention and contrast cites are left to T34 and T36. (h) The event `ev6` (a holiday) on a day pair reads `cause kind holiday has no product test`, not the day-pair state, because the gates read the cause kind first (T28's order; a test pins it). (i) The case's players file ties out, so `(all), n not checkable` is 3, not 4, in the fixtures built from set B. The gaps that remain are in `status/T32.result.json` (`unverified`) and in `work/final_report_notes.md`.
18. **Fix of the review of T26 to T32 (groups G1 to G6; run wf_8908651d-ef1).** (a) `relation.scope_share` is withheld whenever `scope_moved` is `cannot_say` (a net change of 0 or under the gross floor), as the shares of a split are; `scope_share_base` is still given (4.9, the relation family row, which say `withheld under share_floor` only). (b) An event whose scope matches no cell of the finest split (a dimension that is not a column, a value no row holds or a value in another case, values that no one cell holds together) has no relation: the events table reads `scope not checkable` and condition 3 reads `the scope's share was not read` (2.6 names only a dimension that is not a column). No sentence says `matches no cell`; the words of the unknown-dimension case are reused. (c) `hypotheses.fit` for an event reads `same sign` for `segment_holds_movement` only when the relation's `scope_moved` reads `yes` (9.2 row 1, text unchanged, now enforced by the code); a segment is as before. (d) The change-log reader reads the `text` and `scope` cells with each run of white space (a line break among it) as one space, and refuses a text or scope that holds ` | ` (the cell tested with a space added on each side) as `<file>: row N, column text|scope: <cell> holds ' | ', which separates the parts of an event`; 2.2 and the format of the event's description line are silent on both. A bar with no spaces stays allowed and is escaped by the tables. (e) `readers.changelog.event_name(text)` is the one rule for the name of an event (the text before its first colon, trimmed; no colon: the whole text). The reader, the events table (`gates.events`), `verify_binding` and `verify_figures` call it, where the verifiers cut the description line at its first `: `. A name that holds a colon with no space after it or a time of day (`Maintenance 02:00-04:00 UTC: ...` is `Maintenance 02`) is the short name in every check, so a sentence that writes the long form is refused (D13). `verify_binding._names` tries the longest names first and gives equal names to the declared event; the reader does not refuse equal names. (f) D16 typed `run_check`: the check must be a key of `CAUSE_TABLE[kind].product_checks` of the event's cause kind (`the check <c> does not test a <kind>`); `<scope>` is `new <the sentence's segment value> players` (`new players` for all); `expect.metric` and `expect.segment` equal the sentence's, `expect.relation` is `inside_range` for `rollback` and `pause` and `none` otherwise, and every figure field that the check does not read is `none`; D15 reads the sentence without the white space around it. (g) D16, every clause after the first `;` of a typed test and of a free-text action is matched whole against one shape: an F3 clause read by `verify_binding.lag_frame` (its figure, `day` or `days` and the series, with `relation.lag_start` cited), the counts template, `the log may be incomplete`, the installs statement (`verify_binding.INSTALLS`), or a statement of unread names with `could not be checked` once (a trailing full stop is taken off first); the names come from the global vocabulary (`SHORT_NAMES` plus `UNREAD_PHRASES`) while condition 6 still asks for every phrase of the gate's own list. The 32 markers of `draft.ACT_MARKERS` are looked for with the engine of check 4 (`verify_claims._pattern` over every reading of the text), so a hyphen, a line break, a no-break, thin or zero-width space, a doubled space or a look-alike letter no longer hides a marker (item 15 (b) names one list; it is still one list). (h) D15: a sentence of `reasons` that writes `precedes the onset of` or `is dated on the onset day of` gets the line `frame in a reason: a reason has no frame`. (i) D8: `verify_gates._ONSET_FRAMES` is gone; check 5 reads the frames F3 (above 0) and F4 with `verify_binding.BEFORE_ONSET` on the squeezed text, so capitals, a no-break space, a line break and a double space no longer evade it. (j) 3.7 and item 17 (b), `players_tie_out` also fails when a period that holds a day of the before, base or current window has no row of that day in the players file and the breakdown counts players in that period: `<period>: the players file has no row of <this day|YYYY-MM-DD> and the breakdown counts N` (the first absent day; a cell of 0 needs no row, which is the fix run's addition); the effect is as for a mismatch (family `lifecycle` withheld, action `fix_tracking`). (k) 3.7 and 4.8, the `lifecycle` entry `new_change_pct` with no text (a change from no new players) is withheld: `computed_table._SHARES` holds three pairs (split `share_of_change`, relation `scope_share`, lifecycle `new_change_pct`), the Lifecycle table prints `withheld` and the prompt line carries `WITHHELD`. (l) Item 17 (f), the fit `new_players_move_with_movement` reads `lifecycle W1 all new_change_pct`, `new` and `new_previous` and the headline's `change_pct` (four ids, `new_change_pct` first) and decides the move floor on the exact counts, `|new - new_previous| >= move_floor * new_previous`: at exactly 10 % it fits, and a fall that prints as -10.00 but is -9.997 % is `cannot_say`. (m) 3.6, `partial_window` also withholds the family `lifecycle` (W1 entries); the code and `PARTIAL_FAMILY` did already, only the contract text drifts (also its fixture `partial_failed`). (n) The plan places T30 after T29 for this fix: T30 gains `depends_on` T29, modifies `verify_reasons.py` and `verify_gates.py` (the new text reads `verify_binding.lag_frame`, `squeezed`, `INSTALLS`, `BEFORE_ONSET`, which T30 adds), and its layer is 24; the layers after it move up by one (T31 25, T32 26, T33 27, T34 28, T35 29, T36 30, T37 31, T38 32). (o) **Not fixed on purpose.** `partial_window` withholds `lifecycle` (code unchanged, contract text only); `tests/test_gate_seeds.py` (three seeds) is kept because the task entry, 9.4 and design 11 require three seeds; a free-text action's first clause is free (an F3 phrase there without the event's name written twice is read by no frame). The gaps that remain are in `status/T26.result.json`, `T29`, `T30` and `T32` (`unverified`) and in `work/final_report_notes.md`.
19. **Built by T33 (retention reader and cohorts).** (a) `readers.retention.read_retention` refuses, besides the 2.5 list, a `retained` above its `cohort_size` ('is more than its cohort_size (N)') and a table that mixes day cohorts with 7-day cohorts ('one cohort grain only'); a blank retained, a hole, a duplicate, a changing cohort_size and an undeclared age are kept; the `header` parameter of the stub is not read (the reading depends on the file alone). (b) A cell the table lacks is read as a blank one in the unit of the other rows of its age: `missing` when due, `not_yet_observable` otherwise (inside the lag a blank cell is `provisional`: `cell_state` tests the lag before it tests whether the cell is blank; item 25 (w)). (c) `cohorts.retention_range` gives the rank of `rank_changes` (`cannot_be_judged` when n < 4) for two or more usable tiles and raises ValueError('the retention at age N needs two whole windows of 7 cohort days') for fewer than two (4.7 said: fewer than 6 usable tiles gave `cannot_be_judged`); the caller must catch it. (d) `cohorts.retention_cells` emits the current-against-base cell (W1) only; the cell of the base against the window before it (W0) is built by the pipeline from shifted windows. Level 0.95 for `all` and 1 - 0.05/m_seg for a segment, m_seg = segment values times declared ages (counted structurally, so a segment whose own comparison is withheld still counts). (e) `cohorts.event_contrast` needs both sides observable (4.9): a provisional side gives none. (f) `cohorts.installs` leaves out a segment whose base-window installs are 0 (a change from nothing is a division by zero); `InstallsResult.installs_onset` is None for 7-day cohorts and for a table of fewer than 42 days. (g) `cohorts.segment_sum` compares the sizes always and the retained counts only when none is blank, over the rows that are present; a row that a cohort not yet due lacks is not a row that is not there, so that cohort is not compared and the answer, unless a cohort that is there fails, is None (item 25 (w)). (h) The Newcombe ends are not clamped to [-1, 1] (they stay inside by themselves); `wilson` sets the ends of 0 of n and n of n to exactly 0.0 and 1.0 and clamps to [0, 1]. (i) `change_pct` (installs) and `change_pp` (contrast) are Fractions of 1; contrast low/high and the intervals are floats. (j) The committed contract text still says the old thing in 2.5 (refusals), 4.7 (fewer than 6 tiles), 4.6 (clamp) and 4.9 (a segment with no base installs).
20. **Built by T34 (retention in the pipeline).** (a) `diagnose.prepare` refuses a header that declares a retention age of which the retention file holds no row (an InputError that names the age and says to list the ages the file holds); this includes the default ages 1, 7 and 30 (`retention.ages`, read by the header and not an entry of `parameters`) on a file that holds fewer, so a header that declares no age needs a file with all three. Without it `parts_sum_to_total` failed on the absent rows and withheld the movement for a reason the user could not find. (b) An age that is not yet observable is not compared (no movement, no split) unless it is the first declared age of a retention headline, whose `partial_window` withholds what it moves (a DAU run with a declared age 7 printed a D7 movement from the one cohort that had reached it). (c) The `segment_sum` flag is exempt from withholding by a failed check (`quality._NEVER_HELD = ('retention', 'segment_sum')`), as the check that holds the others would otherwise hide its own cause. (d) `cells_not_observable` counts ledger entries (a row in a window), so one late cohort day on the case is 3, not 1. (e) A retention headline always carries the `relations_not_computed` gate; on two weeks of history it also fires `history_short`, `five_percent_unreachable` and `retention_no_history` together (none is merged); a contrast is written only for an additive headline; the segments of a retention split are in alphabetical order. (f) `--retention` with `headline: retention` and `--breakdown` together is refused (exit 2); a retention headline uses the cohort windows of the header. (g) The D13 contrast example rows (export cells 67 and 68), the frames rows for the installs statement, the F4 slot swap and the export rows 52, 54, 55, 58 and 59 are left for T36 (the verifier has no contrast frame and no definition-cited rule before it): the harness passes 106 sentences after T34 (the plan said 108), 132 after T35 and 165 after T36. (h) Not guarded by any test (T34's mutation list, 5 of 42 changes not refused: 2 equivalent, 3 unreached): the week-cohort filter of the retention split (no test reads 7-day cohorts through the pipeline); the premise and the headline range at the first of two declared ages (T35 closes these two); an interval with one withheld end. (i) The committed contract still says the old thing in 2.5 / the parameter table (the default ages and the absent-age refusal), 6 (`partial_window` for a retention headline) and 8.2 (the D13 contrast rows).
21. **Built by T35 (contrast fits, the premise's retention reading, the gate states on file sets B and C).** (a) Blocker `new_players_not_read` is raised by a rival acquisition whose fit is `cannot_say` with the phrase 'new players were not read' (9.5 said: whose distinguishing prediction is `cannot_say`); installs under the move floor were read and raise none, so on the case it appears on set A and not on B and C, as the contract's example expects. (b) Blocker `contrast_not_comparable` fires once per logged event with no contrast entry, when a retention table was read, the headline is additive and the event's scope is `all` or a column of the retention table (a release of country=US, a crossed scope or a retention headline raise none); on set B for ev1 to ev6, on C for ev1, ev2, ev3 and ev6. (c) The segment fit of an additive headline reads the segment's rate_change_pp and its retention interval at the headline age: detail 'iOS D1 retention +1.51 pp, 97.5% interval -1.54 to +4.56 pp'; the point estimate decides as for an event, a provisional cell is `cannot_say` ('does not exclude zero'); the case's iOS segment fits `does_not_fit` (its D1 retention rose while the DAU fell). The words and the entries listed as read are T35's choice, 9.2 names the entries only. (d) The installs fit is decided on the printed `change_pct` (-10.00 fits, -9.99 is under the floor); a fall of 9.996% prints as -10.00 and counts as at the floor (unverified on real data); the lifecycle fallback for the whole is decided on its counts as before. (e) `Fit.detail` holds the full wording of a fitting rival ('below the base week on 7 of 7 days, first on 2026-11-23'); `hypotheses.fit_reading` (used by `tables._final_reading`) shortens it to 'first below the base week on 2026-11-23' with one regular expression; no field is added to `Fit` (it would change the keys of the JSON). (f) `hypotheses.contrast_unread(ledger, scope)` is public and gives the phrase of a missing contrast ('the retention contrast has too few comparable cohort days', 'retention was not read', 'the scope is not a segment column of the retention table'). (g) The harness passes 127 sentences after T35 (the plan said 132): four planned rows (export cells 131, 169, 175, 181) cannot run in `tests/rules_harness.py` (its `fixture()` keeps the base gates for a ledger recipe: T18's harness gap, closed in T36), and the D16-campaigns Pass (cell 176) is row 14 of `reasons.json` in the new wording. (h) Only seeds 44, 1 and 2 are run on the two-week table and none on the six-week table; whether condition 6 closes ev5 on every seed of the six-week table is not known. (i) The committed contract still says the old thing in 9.2 (the segment fit and the installs fit have no wording), 9.5 (`new_players_not_read`, `contrast_not_comparable`) and 8.2 (the counts of example sentences).
22. **Built by T36 (retention words and binding, the retention replay, the harness gap, the last cleanup).** (a) The installs clause of an event sentence (D13, F4) is read against the ledger: the statement where entries `first_day_below_base` or `first_day_above_base` exist for the series of the frame, 'the daily installs of the scope were not read' where only other installs entries exist, 'the installs of the scope were not read' where it has none (the earlier check read the shape only: any of the three clauses passed); the case ledger holds the days, so the default F4 clause on the case is the statement. (b) D8 against D19, decided by the default of item 11 (a): 'K of M looks exceeded' is allowed when `looks.k` and `looks.m` of the declared series are cited and no range entry is; with `looks.m` alone it is still refused. The change is in `verify_claims.py` (`_faults`), `verify_gates.py` is unchanged. Still the owner's decision. (c) The definition entry is asked only of a sentence whose metric has a retention `definition` entry in the ledger (the first draft asked it of every sentence that declares an age and broke 7 cases of test_verify_binding and 16 of test_table_72). (d) The rules harness (`tests/rules_harness.py`, `tests/recipes.py`): a ledger recipe now computes the gates again from the ledger of the recipe and writes their gate entries again (`compute_gates`, `gate_facts`; `Fixture` keeps the events of the run), so the four rows of T35's gap (export cells 131, 169, 175, 181) run and are back in `contrast.json`. (e) D10 (mix and rate): a sentence names its dimension and writes `marginal`; both effects of a split are cited; `audience`, `mix shift` and `shifted toward` ask for the two shares of the segment; `shifted toward` needs a rising share (equal or falling is refused); the reversal form cites every rate term, reads the direction word against the opposite sign and stands only if the reversal entry reads yes. The oracle differences 11, 13 and 22 (a rate or mix sentence names the dimension; `distinguishable` needs `binomial noise only`, the interval and looks entries and is never worded for a contrast; the reversal form cites every rate term) are written from the contract text, since the export is silent. (f) The word classes: 11 mix-and-rate forms (no mix effect, no rate effect, pure rate change, pure mix, pure, purely, entirely, solely, merely, only in the mix, not in what players do) are refused in a sentence about a rate or a mix effect; two retention forms (`cohort quality`, `the release hit everyone`) are allowed in kind hypothesis only; the each-form test refuses 487 forms in all. `binomial noise only` and `distinguishable from sampling noise` are registered phrases. (g) The F5 contrast frame reads each slot against its entry: the rate from the event (rate_from), the rate before it (rate_before), the days of a side (days_each_side, with `day` and `days` told apart), the date of the event, the series and the age. (h) NOT implemented, no check and no test: the D10 words `behaviour` and `within <segment>`, the D19 words `install` and `cohort`; the fifteen lifecycle words are read only in a sentence that cites a lifecycle entry. About 18 of the 46 rows of `retention_words.json` are rows that no example of the contract states (one per refusal of D10, D19, the installs clause and the looks phrase, and the battery rows); their first words of refusal are chosen by T36. (i) The closed schema offers no product action while the gate of an event is closed, so the replay on file set C holds no action sentence and no refused sentence; its test asserts the gate closed at condition 6, ev5 not offered, the contrast sentence and the investigation kept, the gate line and the absence of the free-text notice, instead of a D16 drop. The retention replay is hand-written; no model wrote it. (j) Counts: the harness passes 164 example sentences (127 + 37); every one of the 164 distinct records of the contract's example tables (169 cells, 5 repeats) has a row of the same text and verdict, checked against the 13 data files, and cell 176 is one of them (row 14 of `reasons.json`), so the contract's 165 is not reproduced: committed contract line 30 counts four repeats where the tables hold five (F21: contract 169 - 4 - 1 + 1 = 165, tables 170 - 5 - 2 + 1 = 164), and the one real difference is the fifth repeat, D15 Pass 1 = D8 Pass 1 (owner question Q1, closed by that count); battery 9 of 9 (C14 allowed, FT2 refused as D16 free text, A1 allowed with the free-text notice printed beside it: the two asserted gaps of the free-text action stay visible); the completeness guard asserts the counts of the data files (209 rows: 74 Pass, 135 Fail; 9 battery tags; 487 forms and 9 marker variants), not 165 rows. (k) `tests/case/case_numbers.py` is deleted (no file under src or tests names it; the tests assert every figure it printed, apart from the share of change that it computes for the two crossed cells under the share floor, which the product withholds; the figures that no test held, the least and the greatest earlier change of each country (`tests/test_rank.py`) and the contribution and the base and current share of each crossed cell (`tests/test_decompose.py`, which now pins every column of the crossed rows), are pinned there); the plan's `rm -f` is a no-op in the sandbox and deletes the file on a clean replay; the committed design docs may still mention it. `tools/check_sections.py` now treats a file that a later section lists under '- Delete' as no longer quoted (it must be gone from the sandbox). (l) The committed contract still says the old thing in 8.2 (the counts of example sentences), 8.3 (D13 installs clause, D19 definition entry), 8.4 (the mix and rate class) and 8.7 (the battery).
23. **Built by T37 (the package README, the root README row, three shell checks).** (a) No contract change. The package README prints no count of tests, rule rows or forms (F19 removed 4,136, 209 with its 74 and 135, and the sections What the tests guard, Decisions and the table of stand-ins for the model); it states 164 example sentences (not the contract's 165, see owner question Q1), 17 word classes, 21 header keys, exit codes 0 to 5, at most 30 events, a 20 MB cap and at most 6 propose() calls; nothing reads these numbers, so a later task that adds a test or changes one of them changes the README with it. (b) Three shell checks guard the README and are not committed: the imported names (the lines that begin 'analyst_iv: ' and 'analyst_iv.proposers: ' against an ast scan of src; no other line may begin with a module of analyst_iv and a colon), the 15 methods of the named-not-computed list (compared without regard to case), the three places of the root README. 23 changes, 21 refused (the change of the test count went with the count); the two not refused are prose by design (a method written in lower case, the status sentence). (c) The root README (slice 1's file, outside the project) is patched in three places and `git apply --check` accepts the patch on main's file. (d) The demo of the README (a temporary folder, make_files.py, diagnose --no-model) ran once as written and exits 0; the large-brief figures (400,000 one-letter paragraphs: about 9 s, about 860 MB, a 90 MB diagnosis.json, status 5) come from one run on one machine. (e) T38 (the live run) is a procedure with no section yet: the assembler must write it from the final.json entry (command, bound of 6 propose() calls, spend limit in the provider console, what to record, write the result into the README by hand). The README's status and 'What is not verified' stay as they are until that run is made.
24. **Built by the fix run for the review of T33 to T37 (groups G1 to G7; 26 findings confirmed, 5 refuted).** (a) D19, the age a retention sentence writes: the sentence writes the age it declares as D<n> (repeating it is allowed) and no other; no D<n> ('Next-day', nothing) is refused as 'writes no age'; a lone `d1` counts as D1, a fullwidth D1 beside D1 passes, and a lone `W1` is refused as 'the age written is W1; the sentence declares D1' (item 25 (g); the list of this sentence named `d1`, `W1` and a fullwidth digit as 'writes no age' until the third pass over the text, item 25 (v)), another age as 'the age written is D<k>; the sentence declares D<n>'. The committed contract says only 'writes one age'. A frame-only sentence of an event or a relation on a retention headline cannot write D<n>, so it declares no age. (b) D19/F5, which sentence is a retention sentence: any sentence that cites a contrast entry is one, whatever metric it declares (contrast entries carry no metric key), and so must cite the definition entry; installs, relation and event entries do not make a sentence a retention sentence. (c) D13, the installs statement (in the filter of an event sentence, as a standalone 'where' sentence, in a product-action clause): read slot by slot against the installs entries of the series (the percent with the sign of fell or rose, the days below or above the base week, the days of the window, the first day), not by shape; the series comes from the frame or the declared segment, the series words and the noun 'day(s)' are not compared. (d) D10: 'shifted toward' and 'shifted towards' are one form; 'moved toward(s)' is not read. (e) The committed contract 8.2, D10 row, Pass 2, and the Fail beside it, change: 'The audience shifted toward Android: its share of installs rose from 38.3% to 54.4%.' must end ' at D1.', because the sentence declares D1 and (a) refuses a declared age that is not written; the committed contract and the example export still hold the sentence without it, so the rule data match 163 of the 164 exported example sentences by text until the contract is revised (check_coverage reports 0 errors). (f) D19, provisional cells: `distinguishable from sampling noise`, and its negation, are refused when the retention cell_state of the interval's cell, read from the ledger, is provisional or not_yet_observable (the interval may still be printed with `binomial noise only`); the committed contract says only 'allowed with the interval entries cited'. (g) D19, wording against the interval: `distinguishable` needs both ends of the cited newcombe entries on one side of 0 and `not distinguishable` (also `not-distinguishable`) needs an interval that holds 0, read on the printed 6-decimal text as hypotheses._decide reads it; the interval entries cited must be those of the declared segment (seg=all stands only for no declared segment). The registered phrase list gets no synonyms (`chance`, `sampling error`, `excludes zero`, and a negation worded with a word outside the closed negator list still pass, by design: closed lists, owner question 6); `isn't distinguishable` and a denial with a listed negator are read (item 25 (k)). (h) D10 on written words: the mix-and-rate word rules (both effects of one split cited, dimension named, `marginal`) also fire when the sentence's own text holds `mix effect(s)` or `rate effect(s)` in any case (the brief's quoted words in a premise sentence excluded); `D10-no-effect` stays a Pass; words that are legitimate elsewhere stay citation-triggered. A hyphen inside `mix effect` evades the binding-side trigger (the claims-side list reads the normalised text); a hidden character no longer does (item 25 (h)). (i) D8/D19, `K of M looks exceeded`: K must equal the `looks.k` entry and M the `looks.m` entry when cited, also inside the distinguishable sentence; item 22 (b) (the phrase stands without a range entry when k and m are cited) is kept. (j) 4.11, the looks count: an interval or a contrast is counted as exceeding 0 when the figure its entry PRINTS (six decimals, half up, a zero unsigned) lies above or below 0, not the float it was computed from (a low of 0.0000000248 prints 0.000000, which the table shows and the gate reads as not excluding zero). The points in the words of a fit round half up and write a zero without sign (+2.05 for 0.020450, 0.00 for -0.000040); rule 3.4 already said so. F21 checked the claim that gates.py and verify_gates.py print p_min half to even (1/32 as 0.0312): it is false, the gate line prints the text of the range.p_min entry (gates.py reads Fraction(texts[(W1, p_min)])), so 1/32 prints 0.0313 as the entry does (checked on a 33-week case with n 31); the claim, the T35 Limits bullet and owner question Q18 are withdrawn (the numbering stays). (k) 3.x contrast rule, the window w: w is the largest whole number of weeks such that the table holds every one of the 7w cohort days before the start and from it; a smaller w is tried only for an ABSENT row, a blank or not-yet-observable cell inside the larger window still gives no contrast. The W0 cells (older windows) are built by `cohorts.older_cells`, not by the pipeline from shifted windows (item 19 said so); `segment_sum` of an older cell is None, and `cohort_size_base` too, when a cohort row of its older window is absent (printed n/a, no entry). A retention table whose first cohort lies inside the window before the base week no longer fails parts_sum_to_total or withholds the DAU headline; `parts_sum_to_total` has its own 'checkable with' texts for the retention case ('a segment column in the retention table', 'a retention table whose segment rows add to its all row'), the breakdown text is kept for the additive case. (l) Input limit, not in the committed contract: a retention table whose segment columns hold more than 60 distinct values together (`all` of a column not counted) is refused by readers/retention.py with an InputError ('its segment columns hold N distinct values (the most in <col>: M); the limit is 60 in all; group the small ones into one value of their column, so that its rows still add to the all row'). ONE constant (`_MAX_SEGMENT_VALUES = 60`), not two caps, because the time bound is the door's 20 MB file limit and not the number of columns (F21: about 22 s and 0.6 GB for 60 values over 7,900 cohort days; 20 columns of 3 values took 2.4 s; the figure 21.5 s did not reproduce); before the cap 4,800 values took about 587 s to be refused. The limit assumes the smallest ledger (one age, two whole windows of cohorts); timings are from one 4-core machine. (m) Wording: the retention headline refusal reads 'the retention at D<age> cannot be taken: no cohort of <window> has reached D<age> by as_of <date>; use an earlier age or a later as_of' when every total-row cell of the window at that age is not yet observable, and 'the denominator of <window> is 0, so no rate is defined' for a window whose reached cohorts are blank or absent; the ledger-over-limit Question, when the retention family is the largest, ends '; the retention table writes the most of analyst-iv-diagnose: it holds N segment values and M age(s); list fewer'. (n) README module count: the package owns seven modules that slice 1 on main does not have (errors, vocab, readers/text, readers/docx, problems, fence, repair) and its own `ledger`, because main has a ledger.py of its own; the committed design says 'eight modules that slice 1 on main does not have' with `ledger` among them (docs/design lines 25 and 38) and is not edited here. (o) Cuts (G7): the dead `table is None` branch of `quality._cells_complete`; two Fail rows of the installs clause in retention_words.json (equal to matrix cells); the `rows` key of test_completeness; the `installs_table` assertion of the print test; one test_cohorts row that was never the sole catcher. Evidence is by mutation and a spy, not proof (weak cuts). (p) Known and not changed (the five refuted findings and the open words): lifecycle words stay free in retention-only sentences (22 (h)); `only`, `just`, `exclusively`, `no mix effects` are outside the closed D10 list (11 (e)); the reader's error echoes a hostile cell whole (contract line 163 asks for the whole cell); a segment column named `(crossed)` or `(total)` relabels a report block because `breakdown.RESERVED` holds only structural names; the installs statement is read against the ledger's entries of the series and not the cited ones (a true statement that drops the cite of window.length_days is not refused for it); the draft prompt does not teach the new D19 reading in words and no model was run against the new rules. (q) After the fix run: whole suite 4,210 tests (gate PASS), rules data 216 rows (77 Pass, 139 Fail), retention_words.json 53 rows (22 Pass, 31 Fail), 487 forms and 9 marker variants unchanged. The README of T37 and the T36 entry of final.json still carry the older numbers (4,136 tests, 209 rows, 74 Pass, 135 Fail); they are set once after the last fix (R4).
25. **Built by the second fix run, for the critique of the whole plan.** (a) Definitions that nothing read are gone (F1): `periods.weekday_counts`, `periods.earlier_windows`, `hypotheses.FIT_STATES`, `verify_binding.KIND_RULES` and its `Kind` import, `verify_claims._empty` (cut only in T36, the last quote; T20, T21, T30 and T32 call it in their eras), `events.evidence_level` (the level that an event prints is `tables._evidence_level`), `gates.CONDITION_TEXTS` (the seven conditions are pinned by the test of the gate line) and the unread `windows` parameter of `computed_table.label_of`. Item 14 above names `verify_binding.KIND_RULES` and `gates.CONDITION_TEXTS`: both are gone, and so is the table of what each kind of claim may cite that section 8.3 states (a question for the owner would bring it back). `recipes.apply` keeps an unread `windows` keyword on purpose: dropping it touches sixteen call sites in eleven test files and about twenty-five quoted blocks, three of them frozen. (b) `tests/schemas.py`, slice 1's checker of the API's schema subset, is not kept (F2): the two closed schemas are compared whole with their expected text in `test_draft.py` and `test_premise.py`; section 5.4 above says that both pass `api_schema_problems` and the committed contract (section 7.1) and design (sections 3 and 11) say that they pass `schemas.py`; no test runs that checker now, and that the provider accepts both schemas is checked only by the first call of T38. (c) The ledger recipe `ratio` sets `header.headline` to retention (and the header metric to the retention metric), so that the gates read `closed: relations are computed for additive headlines` as the contract's ratio fixture says (`LedgerRecipe.headline`; the `fixture()` of `rules_harness.py`). (d) D16, the frame of an investigation (F3): every sentence of action `investigate`, in any section, reads `Read the <source> for <segment>: <observation>` or, for a `split_by` check, `Split the change by <dimension>: <observation>`; the contract gives the frame with an example for iOS only, so the plan's own readings are: the source is the sentence's own check with underscores as spaces ('sdk changelog', 'release notes'), 'break location by age' for `break_location_by_age`, the values of a crossed segment joined by a space ('iOS US'), 'the total' for the segment `all`. A product action that carries an investigation but not the frame, and a sentence that only says to ignore or not to read, discharge nothing: the order rule counts a sentence only if it has the frame. (e) D16, the clauses of a product action (F3): the installs clause is the one the ledger allows, as the filter of D13 has it (the statement where the days of the series are read, 'the daily installs of the scope were not read' where only its weeks are, 'the installs of the scope were not read' where the ledger has no installs entry); conditions 5 and 6 are read in the clauses after the first, each whole, and the first clause of a free-text action stays free, as the contract has it. The name of an event is not scanned for markers (an event named 'iOS 3.4 to improve onboarding' is no purpose marker). (f) The system prompt of the draft gains one clause that teaches the frame of (d). No model was run: whether a model writes the frame is not known until T38; the refusal prints the exact head, so one repair round should do. (g) D19, the age a retention sentence writes (F4): an age is `D<n>`, `W<n>` or `Wk<n>` in any case, with any decimal digits (fullwidth and Arabic-Indic digits too), read on the folded text; `d7`, `Wk1`, `W4` beside the declared D1 are `two ages`; a lone `d1` for age 1 is now the age 1 (before: `writes no age`) and a lone `W1` is refused as another age (`the age written is W1`); an ISO week such as `2026-W47` is no age. `W0` and `W1` are the window labels of the tables and the prompt teaches them: a model that writes one beside its own `D<n>` in a retention sentence costs a retry; exempting exactly `W0` and `W1` is a one-line change to `_AGE`. Number-word ages (`seventh-day`, `day-two`, `long-term`) are no age (accepted). Amends 24 (a). (h) D5, D9, D10, D19, the words of the binding check (F4): every trigger of the check (the reversal forms, `shifted toward`, the audience words, the enumeration, the accounts words, the concentration words, the effect words, `marginal`, the dimension, the N-day form) is searched in the text as check 4 reads it: white space squeezed, hidden characters read as nothing and as a space, emphasis marks, look-alike letters, case and dashes folded; a new trigger word must go through `_found`. D5: the name of a segment other than the declared one is found in any case when it has four letters or more or a lower-case letter, and as written when it is short and in capitals (`US`, `ROW`), with hidden characters folded; the declared segment written as its complement (`non-`, `not`, `except`, `except for`, `excluding`, `minus`, `without`, `other than`, `apart from`, and `but` after `all`, `any*` or `every*` with at most one word between) is refused with `D5 text negates the declared segment`; the noun of `S is the only <noun> that fell` must be the dimension of the cited segments (the plural was cut: no test held it). Accepted remainder: look-alike letters inside a segment name, `the United States` for `US`, `not on iOS`, `outside iOS`, a hyphen inside `mix-effect`. Amends 24 (h). (i) D2, the direction word and the period tokens (F5): `up` and `down` also read the figure before them (`7.99% down`), except an `up` or `down` that `to` or `by` follows, which belongs to the next figure (`fell from 5,688.7 down to 5,234.4`); the message for a fall written without its sign says which of three it is (the sign; a word D2 does not read, with the list of the words it reads; Markdown round the figure). A date written with dots, day first and with a four-digit year (`30.11.2026`), is a date and must be held by a cited entry like an ISO date; a day that does not exist (`31.02.2026`) is only text; any other dotted chain (`3.4.1`, `01.01.25`, `1.12.2026.1`) stays a version. `verify_claims` still defers every direction word beside an unsigned figure to D2, so a word is told once. The committed contract (8.2, the D2 rows) says only `below` and `above` and lists only the ISO forms. Markdown round a figure is refused (nothing is stripped); the verb list of D2 is narrower than that of D6; a two-digit-year dotted date passes as a version. (j) 8.4, check 4 (F6): a sentence that holds a blank character (zero-width and format characters, fillers, the Braille blank, tag characters) is refused with `D14 hidden character (U+XXXX)`, outside the quotations of the brief in a premise sentence; the committed section says only that the engine reads hidden characters as a person does. Event nouns (D12, D13): only the closed-world words (D12) of the declared event's own text, when its entry is cited, are the event's own words; the name of an event that holds a listed word of another class (`Major update`, `Big sale`, `Good Friday release`: the D6 quantifier) cannot be named in a D13 sentence. The committed section names no class and its D12 row says `a cited event's text or kind`; the owner has not decided (a question for the owner would exempt the name phrase of the declared event). The slots `<factor>` and `<metric>` of the registered counterfactual form are read by every class like any other words. Look-alike letters of the lower case `b f m n t z`, the Greek capital zeta and small capitals are not read. (k) D19 and D8, the registered phrases (F7): a word of the stem `distinguish` stands, in a sentence that cites a retention or a contrast entry, only inside `distinguishable from sampling noise` and `not distinguishable from sampling noise`; any other use of the stem is read against the cell of the interval (a provisional or not yet observable cell refuses it; this goes beyond 24 (f)). `n't` (straight or curly apostrophe) is read as ` not`: a denial is `not distinguishable from sampling noise` alone, and a phrase with `not`, `never`, `hardly`, `barely`, `scarcely`, `neither`, `without`, `cannot` or `no longer` in the three words before it is refused whatever the interval says; so `isn't distinguishable` and a denial with a listed negator are read (amends 24 (g)); a synonym (`chance`, `sampling error`, `excludes zero`) and a negation worded with an unlisted word (`fails to be distinguishable`, `by no means`) still pass, by design (owner question 6); the three words are counted across punctuation, so `was not 0, is distinguishable from sampling noise` is refused although it affirms. D8 on a retention series: the lookup of the `range` entries takes the age the sentence declares, and the median clause of `larger than all N earlier changes` is compared with the text that the `median` entry prints, not with its value as a number; the pp scale of the median is NOT changed (owner question Q-PP). The word `look` or `looks`, in a sentence that cites a `looks` entry, stands only inside `K of M looks exceeded`; any other use is refused with `D8 range phrase form ('looks')`; the committed D8 row lists no loose form of the looks. Committed lines the code now goes beyond: 219 (`no "distinguishable" wording is allowed` with provisional cells), 443 (the D19 row), 434 (the D8 row). (l) 4.3 and 9.4, condition 4, an onset that is `none` (F9): the contract gives the words `the onset is not located` to the onset `not_located`; an onset that is `none` (no day of the pair starts a run that stays beyond the baseline to the end of the current window) closes condition 4 as well, and now reads `no onset was found: no day of the pair is shown to start a move in the headline's direction that lasts to the end of the current window` in line 4 of the gate line and in `gate.state` (`closed at condition 4: ...`). The words are the plan's own (the contract is silent on `none`) and are recorded as the Refinement on the words of condition 4 for an onset that is `none` (the number in the installed plan is derived by the build); the blocker `onset_not_located` is still raised for `not_located` only. The first words of F9 (`the series does not move in the headline's direction on any day of the pair`) were false for a series that dips and recovers (a three-day fall and then a recovery reads `none`, 14 days checked); the third pass found that, and the fix run R4c-S replaced them with the words above, which state the rule (item 25 (w)). `find_onset` also returns `none` for a day missing from the series, but a missing day fails the check of rows first, every event then closes at condition 1, and the line with these words is never printed for it: line 4 of such an event reads `not read (<gate.state>)` (run, third pass; item 25 (x)). The only copy of the words is `gates._NO_ONSET`. (m) 6, `rows_complete` and the cohorts (F10): a table is valued on a window only when it holds every day (week) of the current and of the base window: `rows_complete` fails a table that stops inside the current window or starts inside the base window and names the earliest missing day and its side, whatever `data_through` says; the window before the base is not required (a shorter history is not refused). A failed check withholds every family as for any other hole (action `fix_tracking`). A retention cohort that has no row is a size that is not known, never 0 installs: the installs of its row and the size of its window are not said (the Installs section says the installs of the scope were not read, and the rival fit reads `cannot_say`), `parts_sum_to_total` says `no row for <cohort> D<age> <row>` and a retention headline reads a cohort with no row as a cell that is not yet observable while the cohort is not due. Recorded as the twentieth entry of the Refinements. The committed lines the code now goes beyond: 302 (`rows_complete`: `no missing period between the first and the last`, `history included`), 71 (2.3: holes are found by `rows_complete`), the `segment_sum` and `parts_sum_to_total` rows (they say only that rows do not add) and 4.6 (a cell the table lacks is blank). `decompose` still divides by the days of the window: only the check refuses an unreached window; a table of weeks and a table with segment columns and an absent cohort are tried at the check level only. (n) 2.5, 2.6 and 6, the readers and the spelling of a segment (F11): `read_players` refuses an empty `player_id` (`<file>: row <n>, column player_id: (empty) is not a player id; a row names a player`), a refusal beyond the contract's list (after the three rows of 2.2 and the second `first_seen` of item 16 (a), which that item calls a fourth thing, this is a fifth; the number is not printed in the plan); `read_retention` refuses a table whose single segment column holds `all` in no row (``column <name> is not one of the fixed columns and holds `all` in no row; remove it if it is a percent, a rate or a note, and write `all` in the total rows if it is a segment``), before the limit on the number of segment values; total rows written `All` count as no `all`; wide and percent-only exports are still not read. `rows_complete`, with a breakdown and a retention table, fails a retention column or segment value that differs from the breakdown only in letter case (`retention platform=ios and breakdown platform=iOS differ only in letter case`), so a one-letter mismatch withholds every figure until a file is changed (the plan's choice: a failed check, not a note); only letter case is looked for, and a segment the breakdown lacks in any letters is no fault. (o) 2.1, the Brief row, and the design bullet for the Word reader (F12): the reader reads what a person sees in a paragraph: `w:t` as text, `w:tab`, `w:ptab`, `w:br` and `w:cr` as one space, `w:noBreakHyphen` as a hyphen (only the children of a run count; the tab stops of a paragraph's properties are no tab), and looks through content controls (`w:sdt`) of the body, of a table and of a row, at any depth. It refuses text marked hidden directly on a run or a paragraph mark by `w:vanish`, `w:specVanish` or `w:webHidden` (a mark switched off by `0`, `false` or `off` is not hidden text). Not looked for, and so possibly read: text hidden through a style, white or tiny text, the text of a text box inside a paragraph. The committed contract (line 39: `hidden text` unqualified, `text boxes ... are not read`) and the committed design (line 38) say more than the code does until they are revised; item 8 above is narrowed in the same words. A table of contents that Word writes is believed to mark its page numbers `w:webHidden`, so a brief that holds one would be refused as hidden text (not tried on a file written by Word). Seven of the 31 changes the T02 record lists as caught by no test are now caught (the tab and the pipe delimiters, the frozen `Fact`, the join of the runs of a word, the line break between the paragraphs of a cell, the cleaning of the text, a document with no body); 24 stay recorded. (p) 7.1, the cap of a `coincides` sentence (F14): the committed contract gives the 500 characters to a `coincides` sentence with the frame F4; the built default (the owner's answer: the defaults stay) gives the 500 to every `coincides` sentence, whatever its frame, and every statement in the plan now says so (the comment of `parameters.TEXT_CHARS_F4`, the docstring of `verify_evidence._cap`, the prompt sentence `500 for a coincides sentence`, the T03 test name, the Limits of T18). The restricted reading (500 only for a sentence that lists events) is described as the twenty-first entry of the Refinements, with the places that change together; it is not built. The lines that still say `with the frame F4` are the committed line 319 and the lines 524 and 604 of this file; how a model reads `500 for a coincides sentence` is shown by no test, only by the first call of T38. (q) Design 3 and the testing table, the independence of the project (F16): the committed design says that a script lists every `analyst_iv` import of `src/` and `tests/` and refuses any name outside the nine, and that a script run in the gate (`check_headers.py`) checks the names kept. Built: the first as a test, `tests/test_independence.py`, which reads every `.py` file of `src` and `tests` with `ast.walk` (so a lazy import, a star import and `import analyst_iv.x` count) and refuses any name of slice 1 beyond the nine; the second as a tool of the plan, `tools/check_headers.py`, run by the gate and not delivered with the repository, because the tree it compares with (slice 1's plan tree at `d9a6907`) is not a folder of the repository. Reach, stated in T00, the README and the not-verified bullet: static imports and text, not `importlib`, `__import__` or names built from strings; `import anthropic` in the package's own modules is refused by no scan (only the load test checks the SDK, for slice 1's modules); the lab's name is searched in any letter case, with a space, a hyphen, an underscore or nothing between the two words, in every file under `tests/` except `__pycache__` (the compiled files hold the checkout path). The three test headers (`blanks.py`, `conftest.py`, `test_independence.py`) are checked by no tool. Entry 22 of the Refinements records the difference from the design; the committed design lines 37, 56 and 162 stay until revised. (r) Slice 1's later guards (F17, DER-02): slice 1's plan changed seven of its test blocks after `d9a6907` (commits `e2646f1` and `3436a01`; every source block is the same at the branch head, checked by comparing the fenced blocks of the two versions). Of the 65 rows added there, 45 are carried and 20 are not (`test_report` 8 rows and 5 assertions, `test_gates` 2 rows and `test_counts` 9 rows have no code here; one row of `test_figures` changes nothing, because widening `(0xFFF0, 0xFFF8)` to `U+FFF9` is equivalent). The sandbox gains 41 rows, tests only: 27 rows `next-to-U+XXXX` that refuse each of 27 effective widenings of the ranges of `figures.is_blank` (the old file refused none of them; 7 more widenings change nothing), and 14 others (a quotient printed with an exponent, a character reference of 5,000 digits, an exponent with a size word, a rounding that is no more precise than it is written, three number cells, two name rows of the quote check, the count of words and of ids left out). The rows are made from the `unicodedata` of Python 3.12, so another Python can assign other code points. (s) The origin headers (F18): each of the 22 derived files names its block in the Origin sentence (the block path and the lines of its fenced text in `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md` at `d9a6907`, which is on the branch `main-88v6ax` and not on `origin/main`: a branch cut from `origin/main` needs `git fetch origin main-88v6ax` before `git show d9a6907:<path>` prints the plan); no tool of the build reads the line numbers, they were checked once, and again for every header by a one-off script outside the plan and the gate (`work/check_origin_lines.py`, 22 ok and 0 bad when re-run in the third pass; the plan text says so) that frames each range with its file marker and its fences. `tools/check_headers.py` now also checks the lists: `New here: every other definition` means every definition of the file that no list names, none of which may be in the origin; a file that keeps under 90 percent of the origin's definitions needs a `Left out here` line that accounts for the rest; an `N other definitions` count must be the true number. That found four changed shared definitions that no list named (`draft._FIELDS`, `draft._RULES`, `report._CUT`, `tables._withheld`, now under Adapted) and three definitions of `ledger.py` left out and unnamed. The committed design promises less than the tool does, so no design text is contradicted. (t) Chunk 6 of the second fix run (F19 to F23 and FD). F19: the package README prints no count of tests, rule rows or forms and has no What the tests guard, Decisions or stand-in table (two sentences stay in Install and run); the status sentence The live run has not happened stands once; a paragraph What is sent says what reaches the API (brief and header lines, change-log text, segment names with figures, base names of files, the closed schemas, on a repair the previous answer and the problem lines), at most 400,000 characters per draft call, possibly the provider's fallback model, and that the repository holds no production, customer or employer data; the fence sentence says untrusted text reaches a prompt only inside a fenced block and that segment and metric names also appear as enum values of the output schema, where the checks bind them; the false sentence a paraphrase that uses no listed word passes is corrected (inflected and hedged forms of listed words pass, 28 of 28 tried; the code is unchanged; Q6 recommends writing the inflections out and a two-filler rule for multiword causal phrases). T37 loses the mutation of the test count. F20: T38 prints the sentence text and every stored problem line with repr (stored problem lines quote the model's words raw: 1,484 of 135,603 in a fuzz of the rule rows), refuses a reused run name with test ! -e (tee -a was left out: after the refusal it changes nothing), and names the five runs of Step 3 as the list that Step 4 reads; the ledger of the draft call is measured by the assembly (common.MEASURE_SCHEMA 3, measured.json ledger_case holds case, six_weeks and limit): about 360 entries and 70,000 characters for the case, about 85,000 for the six-week input, far below 400,000. F21: Q1 is closed by the arithmetic (status closed), Q18 is withdrawn (numbering kept; 29 live questions of the first 30 entries, 38 of 39 after FD), Q5 gains 13 of 15 passing words and the refused two, Q9 and Q10 the measured bounds (22 s and 0.6 GB; an echoed cell at most 131,072 characters, a message at most 21 cells), Q11 the true effect of a column named (total) or (crossed), Q12 the true premise (a free-text product_action under another kind is refused by D16; only kind acts with a plain action passes), Q25 the 9.1 of the contract; question statuses are now five (open, default, answered, closed, withdrawn). F22: the refinement list grows by four entries (the cuts of a ratio dimension and the reversal of the crossed cells; what rows_complete finds in a ratio or funnel table; the reversal of a ratio split; a day with no denominator in a rate series) and the entry about parameters is rewritten (20 entries counted from the built file, three names of the table are not entries; contract 5 does hold the sentence that every parameter is printed); Amendment 2 counts the modules whose first line is # Origin: (seven) and names the one without; parameters.py gets a comment; T03, T07, T15, T23, T25, T28, T33 and T34 cite committed sections exactly. F23: final.json depends_on of 23 tasks equals the set named in each task's own Depends on line, and lint_document compares the two and the Step 5 wording of T00 to T17 with the Tried on column; the Base paragraph says the plan must be committed on a branch that holds 07c17df and gives the recovery (git merge 07c17df stops with one add/add conflict in slice 1's design file; git checkout --theirs, git add, git commit; then git rm the slice 1 plan that main does not hold), tried in a throwaway worktree and not on the real branch; glossary rows Mapping, Retention words, Reference papers and Writers; T06 says its vectors were typed from planning notes and checked against the formula only, neither paper could be read. FD: owner questions Q31 to Q39 (adv, roles, kind, pp, zero, rev, closing, livefail, raw; open, built differs from recommended for Q31 to Q35, Q37 and Q38); refinement 27 (the twelve generators of planted causes: no test asserts that a retention drop offers only predicts none and break_location_by_age); the deferred findings are recorded as Limits and unverified items (T14 gates._range, T20, T29, T32 ruff format, T35, T36 dimension word, T37 false-reject count) and as a subsection of the not-verified part that lists three wordings of the committed contract (lines 435, 256, 168) that the plan leaves as they are. Nothing of the committed contract or design is changed; the committed contract lines 424 and 441 (every form written out) stay contradicted by the closed lists, and committed design line 235 (the Decisions table moves to the README) is contradicted by the cut of that section. (u) Totals and tallies (F24, the last group). The running tallies of the contract's example sentences are gone from the sections of T19 to T36 (Step 4 and Limits); the total is stated once, in T36 Limits (164, all but three are rows of the data files by text and verdict; the three are the D10 Pass and Fail whose rows end at D1 and a D13 Fail with the installs clause, which tests written in code try) and in the README. The chain by era (4 at T18, 18, 39, 46, 56, 64 at T23 to T26, 75, 82, 93, 98, 111, 132, 161 at T36, plus the 3 tried in code = 164) was reproduced by work/fixd-F24/era_count.py as matches of text and verdict against the latest quote of each task, not by a run of the tests at each task; it is the record of examples_passing of T18 to T37 and is not printed. The cut line is 64 (design step 4's 66 minus the two sentences the refinement names, D2 and the last D16 free-text Fail), and refinements() raises when the record of T25 says another number. The Index cells of T02 (96) and T09 (75) equal their Step 1 sentences; T02 Step 5 now says what 71 counts (71 distinct refusing tests, 68 of them the only test that refuses one of the changes). Q1 answers Count 164 and names the four committed statements of 165 (contract 1, design 11, design 12 step 4, design 15), built by a scan of the committed files that raises if the places differ. No row flag was added to the rules data files: rows do not map one to one to records (7 rows of retention_figures.json serve 13 records, 3 records have no row). Not changed: the unprinted fields of final.json (assertions, demo and writer_notes of T19 to T37 still hold the tallies and totals of their own time, for example T36 demo 4,136 tests), and T18 and T22, which say of the contract's 165 about their own rows (true increments). (v) The third pass over the plan text (R4c): a gather of six investigators and a text run with two writers and a verifier, no change to the sandbox, the sections or the committed contract. Two owner questions were added at the end of the list: Q40 `casespell` (letter case of a segment, a column or a log scope; recommended: name the cause and fail nothing; built: exact spelling) and Q41 `event_names` (an event name that holds a word of another class; recommended: exempt the name phrase of the declared event, written whole; built: closed-world words only). `readings` (Q3) gained the D5 readings (name case for a capitalised value, a complement, an enumeration noun) and W0 and W1 as ages, and a third option that takes the D5 case rule back; its recommendation now differs from what is built. `reader_limits` states three Word facts (a table of contents is believed refused as `w:webHidden`, run only on hand-built files; a text box is read twice in a Choice and Fallback file; footnotes and endnotes are not read) and two new options. `players` (three refusals, not two), `retention_reader` (a segment column that holds `all` in no row), `reserved` (a total row written (Total) is not told from (total)), `closed_lists`, `adv` and `design_stay` were extended or corrected against runs. Refinement 28 records that the line cited under a sentence of `diagnosis.md` is cut plainly at `ENTRY_TEXT_CHARS` and that slice 1's figure-aware cut is not carried (recommended equals built, so no question). The amendment `fix2` lists the rules the second fix run changed, and the glossary row of the plan tree and the Base paragraph now say that `d9a6907` is on `main-88v6ax` and not on `origin/main`. After the build: 41 questions, 40 live, 29 open, 6 default, 4 answered, 1 closed, 1 withdrawn, 19 where built differs from recommended, 28 refinements, 25 amendments, the owner box at 1,099 words; the installed document is 6,306,872 bytes, 125,725 lines, sha256 prefix f1ef7565a1de2a26, the same twice. This item also corrects 24 (a), 25 (l), 25 (n) and 25 (s) above. Not run: a Word-written brief, a model against the D16 frame labels, a larger `ENTRY_TEXT_CHARS`, the exit code of the CLI for a (Total) row, two retention segment columns without `all`. Found by the gather and fixed in the next group (R4c-S, item 25 (w)): a cohort whose D1 is not yet observable and has no row in a retention export fails `parts sum to total` and withholds every figure; the words of `_NO_ONSET` are false for a series that dips and recovers; the header of `report.py` calls the left-out definitions mostly the readout of an A/B test, which is false. (w) The sandbox group R4c-S (2026-12-30): three defects that the gather of the third pass found, built by three fixers one after another and checked by an independent verifier in two rounds (round two: pass). S1, a cohort that is not yet due and has no row: `cohorts._View.first_absent`, and with it `segment_sum` and `RetentionCell.absent_row`, no longer name a row that a cohort lacks when the blank cell it would be read as is `not_yet_observable` by `cell_state(cell, header, header.as_of)` (any declared age, the `all` row and every segment row); `segment_sum` then reads that cohort as unread and answers None unless a cohort that is there fails, as it already did for the window before of the older pair, so `parts_sum_to_total` is `passed` (`quality._segment_sums` lists only the sums that are False, so it is unchanged; no `segment_sum_failed` blocker, `n/a` in the retention table) and the figures of the run are printed (before: a retention export as of 2026-11-30 that left out the cohort of 2026-11-29 failed `no row for 2026-11-29 D1 all` and withheld every figure, the DAU headline too). A cohort that is due, or provisional (a blank cell inside the lag), and has no row still fails with `no row for <cohort> D<age> <row>`; a cohort with no row still has no size, so the installs of the scope stay unread and the gates that read them say so. Three rows in `tests/test_cohorts.py` and two in `tests/test_retention_pipeline.py` (the suite collects 4,486, from 4,481), four recorded changes under T33 (113 hand-made changes in all, all caught), the section of T33 re-expanded, the fenced bodies of T34 patched by hand, `T34.red.txt` re-recorded on the tree before T34 (62 failed, 8 passed, from 61 and 7), the T34 record 70 collected tests, and Refinement 20 gained a clause. S2, the words of an onset that is `none`: `gates._NO_ONSET` now reads `no onset was found: no day of the pair is shown to start a move in the headline's direction that lasts to the end of the current window`, which is the rule of `find_onset` (a day missing from the series is the other case, item 25 (l)); the constant row of `tests/test_gate_states.py`, Refinement 19 and the sections that quote the words follow; a scan of the new words against the verifier's word classes gave no hit. S3, the header of `report.py`: its `Left out here` sentence now names the 43 definitions that are not in `tables.py` by kind (the readout of an A/B test, the texts of `What this does not tell you`, the cut of a cited line to the sentences that hold the figures, what is hidden of a model's text while an effect is withheld, the lines of an empty section with the file names and `Readout`; the groups of 26, 4, 3, 4 and 6 were counted once by a script outside the gate), and the header of `tables.py` says that its 65 are the 22 that `report.py` keeps or adapts and those 43; `check_headers` reads the names and the count only, so no tool checks the prose. The other 21 derived files were read for the same kind of claim: three say less than the code holds (`verify_figures`, `verify_claims._used`, `test_independence`: incomplete, not false), none is false (the fixer's reading; the verifier ran `check_headers` over all of them and did not re-derive the prose). Not changed and not run: a table of 7-day cohorts with a not-due cohort that has no row (read in code, tried at unit level only); whether a blank cell inside the lag with no row should also be let off (it is one word in `first_absent`; it still fails the sum); the line `new_players_not_read`, which names a retention table as the remedy for a not-due cohort that has no row although one was supplied; a model reading the new `none` sentence. Side finding, outside the three groups (found by S2, fixed by the group after them: item 25 (x)): line 4 of every event read `the onset is not located` when a failed data check had withheld the onset. Recorded outputs that the group makes false, for the final replay to re-record: the Step 4 run of T34 (the `580 passed` and `144 passed` lines) and every whole-suite count from T33 on (4,481 to 4,486) in the Step 4 blocks and closing commands of T33 to T38; the Step 5 count of T35 (44) is typed and is checked against its record. (x) Line 4 of an event whose onset entry is withheld (S4, 2026-12-30): a failed data check (`rows_complete`, `parts_sum_to_total` or `partial_window`, the three that withhold the relation family) withholds every entry of every relation of every event; the entries have empty text, and `gates._onset_read` read the empty text through its branch for an onset that is not a date as `not_located`, so line 4 of every event read `FAIL; the onset is not located`, which was false (the onset was not read) while `gate.state` said `closed at condition 1: a data check failed` and line 3 said `FAIL; not read (...)` (`_scope_read` already took a withheld entry as not read). `_onset_read` now takes a withheld onset as a missing one (`if onset is None or onset.withheld`, one line) and line 4 reads `FAIL; not read (<gate.state>)`, as line 3 does and as both lines do for an event with no relation; `gate.state` is unchanged (a holiday event reads `not read (closed: the cause kind holiday has no product test (9.1))`). The second value that the function returns, its reason, stays `the onset is not located`; no run prints it for a withheld onset (condition 1 or 3 closes first, and `_state` returns earlier for a headline that is not additive, a day pair or a cause kind with no product test), which was read in the code and not run, and no test pins it (a mutation of it is not caught). The change is recorded as the twenty-ninth entry of the Refinements (the number in the installed plan is derived by the build; the committed contract gives the words `the onset is not located` to the onset `not_located` only). One new test in `tests/test_gate_states.py` (the suite collects 4,487, from 4,486); two more hand-made changes under T35 (46 in all, both caught: the clause dropped, and a withheld onset read as `none`); T35 stays an unsafe section (its blocks were re-quoted whole from the sandbox, its prose edited in both files). All three checks that withhold the relation family were run on the case, only the first is a test row. Not changed: other lines of a report of a failed-check case that are odd for an event whose onset was not read and that are not new (the chance count reads `no onset date` and the lag cells `n/a` beside an onset cell that says withheld; the table `Outside the usual range?` has every cell withheld and is followed by `2 of 4 looks exceeded`; gate line 2 reads `FAIL; cannot_be_judged, n 0`). Recorded outputs that the change makes false, for the final replay to re-record: the first run of T35 Step 4 (189 passed, now 190; its run of `tests/test_rules.py`, 158 passed, was already stale) and every whole-suite count from T33 on (4,486 to 4,487); the newest gate run (L41) says 4,486 until gate L42 is the newest.
