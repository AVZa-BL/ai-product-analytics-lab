# Analyst-IV Diagnose

Analyst-IV Diagnose is slice 2 of 3 of Analyst-IV. It is given a metric that moved between two
windows (daily active players fell 8% week over week, say) and the strict files an analyst has
prepared about it, and writes `diagnosis.md` and `diagnosis.json`: what moved, whether the move
lies outside the metric's own earlier changes, where it sits, which logged changes coincide with it
and when, and what to check next. The model writes every section; code recomputes every figure
written in digits, checks every sentence against an evidence ledger, prints the tables, the gate
lines and the limits itself, and drops what fails. It is advisory: there is no experiment, so the
data show where and when, never why, and no listed causal wording passes.

**Status:** built and tested offline only (4,136 tests pass). **The live run has not happened.** No
test and no command of this repository has called a model, and slice 1's `AnthropicProposer`, which
this package would call, has not been run either. What a model writes on these inputs, how often
its sentences pass the checks and how many repairs a run needs are not known. Every model answer in
a test is a hand-written replay or a fake (see "How the tests stand in for the model").

## How it works

```
files ─► read, all or nothing ─► premise (model, only with a brief) ─► compute entries ─► gates
                                                                                          │
report ◄─ six checks ◄─ draft (model, from the ledger and the gate statement only) ◄──────┘
              │                        ▲
              └─ failed sentences, with the reason, back to the model (at most 2 repairs); then dropped
```

A run makes at most 6 calls of the model's `propose()`: the premise and the draft, each one call
and at most two repairs. That bounds calls, not requests: the SDK may retry a call. A run with no
brief makes at most 3. The provider's own limit is the only ceiling on cost.

## Install and run

Python 3.12. Slice 1 (`../analyst-iv`) is a sibling in this repository: it is installed first, from
its folder, in the same command, and is not declared as a dependency of this package (its `llm`
extra brings the SDK). Referee is neither installed nor imported.

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e "../analyst-iv[llm]" -e '.[dev]'
```

With the environment active, the tests and the linter are:

```bash
python -m pytest -q
ruff check src tests
```

The offline demo writes the synthetic case (a fall of 7.99% in daily active players, seed 44) into
a folder of your own and prints every section that code writes for it, with no model:

```bash
case="$(mktemp -d)"
python tests/case/make_files.py "$case"
analyst-iv-diagnose diagnose --header "$case/header.md" --breakdown "$case/breakdown.csv" \
  --retention "$case/retention.csv" --players "$case/players.csv" \
  --changelog "$case/changelog.csv" --no-model --out "$case/out"
```

Without `--no-model` and `--replay`, the live model is called through slice 1's `AnthropicProposer`
(`--model` defaults to slice 1's `DEFAULT_MODEL`). Credentials come only from the environment that
the SDK reads, as slice 1's README describes; nothing here reads, stores or logs a key.
`--replay FILE` serves saved answers instead: a JSON object of lists, one list for each task
(`mapping`, `draft`). The three files in `tests/replays` are hand-written and name entries by their
location, which the tests turn into ids before the command reads them; they are not meant to be run
by hand.

## The inputs

One flag for each role. Files are strict: long-form CSVs, ISO dates and weeks, a header block, and
nothing is mapped by a model. The door reads every file before any model call, and a file it
cannot read stops the run with the file and the reason (all or nothing). A file may be at most 20 MB.

| Flag | File | Holds |
| --- | --- | --- |
| `--header` | Markdown or text | `key: value` lines: what the metric is and the two windows. Optional when a Markdown or text brief starts with them; a Word brief needs it. |
| `--brief` | Word, Markdown or text | what the person who asked believes about the move; read for the premise only |
| `--breakdown` | CSV | `period`, one column for each dimension, then `value` (additive) or `numerator` and `denominator` (ratio); a `step` column makes it a funnel. An optional row of `(total)` values carries the total. Earlier periods are the history. Needed unless the header says `headline: retention`. |
| `--retention` | CSV | `cohort_start`, `cohort_end`, `age`, `age_unit`, `cohort_size`, `retained` and the segment columns (`all` for the total); counts, never percentages |
| `--changelog` | CSV | `start`, `end`, `kind`, `scope`, `rollout_share`, `text`: one row for each event that may have moved the metric; at most 30 events |
| `--players` | CSV | `player_id`, `date`, `first_seen`: one row for each player and active day |

The header has 21 closed keys, each at most once: `metric`, `headline`, `definition`, `current`,
`base`, `basis`, `aggregation`, `as_of`, `data_through`, `time_zone`, `funnel_steps`, eight
`retention.*` keys (`metric`, `kind`, `return_event`, `anchor_event`, `denominator`,
`window_model`, `lag_days`, `ages`) and `players.active` and `players.first_seen`. A key that is
missing but needed, a window that is not 7 or 1 days long, or a `base` that is not `current`
shifted back 7 days stops the run with one question for each gap (exit status 5); nothing is
guessed. `--current` and `--base` give the two windows instead of the header's. The time zone is a
label: nothing is converted.

Other flags: `--no-model` (ask no model), `--replay FILE`, `--model MODEL`, `--out DIR` (required)
and `--force` (replace the results already in `--out`).

| Exit | Meaning |
| --- | --- |
| 0 | both files written and no sentence dropped |
| 1 | both files written and at least one sentence did not pass the checks; it is listed under Not supported |
| 2 | an input cannot be used, a flag is wrong, or `--out` holds results or cannot be written |
| 3 | an internal error |
| 4 | the model or its replay failed (no credentials, a replay used up, an answer that stayed unusable); nothing is written |
| 5 | the inputs do not give everything a diagnosis needs; the questions are in the report |

## What the report holds

The model writes eight sections (seven without a brief): Premise, What moved, Outside the usual
range?, Where, What coincides, Reasons, Conclusions and Recommendations. Each item is one typed
sentence that cites ledger entries. Code prints the rest, and a section appears only when it has
something to say: Inputs, Mapping, Questions, Data checks, Parameters, and the tables of the
movement, the usual range with the onset and the looks, the splits by dimension, the funnel,
lifecycle, retention, installs and the change log with its relations, the gate line of every event,
the fit line of every hypothesis, the support and data-needs lines of a typed check, the notice
beside a free-text action, Not shown (every blocker, with the input that clears it), Not supported
(the sentences that were dropped, by code and place, never by text) and Provenance.

Six checks read every sentence, in this order: ids and cites; figures (every figure, date and
period equals a cited entry at the rounding the sentence states, with the hedge it carries);
binding (the sentence's typed fields, its words and the entries it cites agree); words (closed
lists of words and frames, 17 word classes); gates (what the failed data checks, the range and the
premise allow a sentence to say); reasons and actions. A hypothesis has a fixed shape and names the
check that would test it. A product action is recommended only behind a gate of seven conditions
for each event, never as the consequence of a cause, and never unless a sentence recommending the
reading of every rival that the data do not rule out (a change in acquisition above all) stands
earlier in the report. It comes in two forms: a typed `run_check` (rollback, pause, holdout, ramp or
experiment, whose observation line code writes) and a free-text action in the model's own words.

Relations, the contrast, the gate and product actions exist for an additive headline on 7-day
windows only. For a ratio, funnel or retention headline, or for a day pair, the change log is still
printed by date and checked, and the state of the gate says why nothing more is offered.

## How the tests stand in for the model

No test calls a model, needs a key or opens a socket (a guard in `tests/conftest.py` closes both).
Two stand-ins are used, and each test file that uses one is named here.

- **A hand-written replay**: slice 1's `ReplayProposer`, served from a JSON file or from answers
  typed in the test. `tests/replays/clean.json`, `blockers.json` and `retention.json` are
  hand-written, and so are the small files that a test writes into its temporary folder. Nothing
  records a live answer, and the report says `replayed from hand-written answers`. A recorder is a
  replay behind a small class that keeps the requests it is asked.
- **A fake**: an object defined in the test, with scripted answers or none. There is one.

| Test file | What stands in for the model |
| --- | --- |
| `test_end_to_end.py` | the replays `clean.json` and `blockers.json`, files written from them into the temporary folder, and a recorder |
| `test_retention_replay.py` | the replay `retention.json` and files written from it |
| `test_cli.py` | small replay files written into the temporary folder, and the fake `NoLiveModel` in place of `AnthropicProposer`, which fails the test if it is asked |
| `test_verify.py` | a replay of answers typed in the test, from the sentences of `blockers.json`, behind a recorder |
| `test_repair.py` | a replay of answers typed in the test, behind a recorder |
| `test_premise.py`, `test_reasons_step5.py` | a replay of answers typed in the test |
| `test_tamper.py` | none: the sentences of `clean.json` are edited and checked |

## What the tests guard

`tests/data/rules` holds 209 rows, 74 that must pass and 135 that must be refused: the 164
distinct example sentences of the rules (each as a model would type it, with its verdict and the
rule that gives it), the 9 battery sentences and the rows made for rules that no example reaches.
`tests/data/forms` holds the 487 refused forms of the word lists, each refused in the context its
row names, and 9 variants of the first clause of a free-text action. `tests/test_completeness.py`
pins these counts, so that a row or a form that is dropped fails.

| Area | Test files | What they guard |
| --- | --- | --- |
| The door and the readers | `test_inputs`, `test_reader_text`, `test_reader_docx`, `test_reader_table`, `test_breakdown`, `test_retention_reader`, `test_changelog`, `test_players`, `test_header`, `test_periods`, `test_ledger` | what is refused before any model call and why, what each reader keeps, the windows of a run, the ids of the ledger |
| The compute modules | `test_decompose`, `test_decompose_ratio`, `test_funnel`, `test_rank`, `test_onset`, `test_cohorts`, `test_lifecycle`, `test_events`, `test_quality`, `test_parameters`, `test_locations`, `test_computed_table` | reference values (Das Gupta's rates and effects, Adtributor's tables, Wilson and Newcombe literals, the smallest p of the range for n = 4, 9, 12 and 19), exact-fraction identities, the onset on hand-built series, the grammar of a location, the order and the withholding of entries |
| Gates and hypotheses | `test_gates`, `test_hypotheses`, `test_gate_actions`, `test_gate_states`, `test_gate_states_retention`, `test_gate_seeds`, `test_gate_seeds_retention`, `test_reasons_step5` | the blockers and what clears them, the seven conditions and six states of an event's gate, the shapes of a product action, and its order rule on three seeds |
| What code prints | `test_tables`, `test_report`, `test_report_sections` | every table and line printed by code, the two output files and their keys, text from a file that cannot make structure |
| The model layer | `test_draft`, `test_premise`, `test_quotes`, `test_fence`, `test_repair` | the typed sentence and the closed schema, the quote check, the data fence, the repair loop |
| The six checks | `test_verify_evidence`, `test_figures`, `test_verify_figures`, `test_verify_binding`, `test_table_72`, `test_verify_claims`, `test_claims_b`, `test_event_frames`, `test_retention_words`, `test_verify_gates`, `test_verify_reasons`, `test_rules`, `test_each_form`, `test_harness`, `test_completeness` | each rule fires on its example and passes the sentence that must pass; the harness that runs the rows |
| The pipeline | `test_diagnose`, `test_cli`, `test_log_pipeline`, `test_lifecycle_pipeline`, `test_retention_pipeline`, `test_ratio_pipeline`, `test_planted_ratio`, `test_verify`, `test_end_to_end`, `test_retention_replay`, `test_tamper` | the command on the case's files, offline, end to end; planted causes; a passing report that is edited by one number, segment or word is refused by the check that reads that part |
| The case and the guards | `test_case_files`, `test_independence` | the generator's files by checksum; no import of Referee, numpy, scipy or yaml, no tenth name from slice 1, no assignment to a slice 1 module, no key and no network in a test |

## What is not verified

- **The live run has not happened.** Slice 1's `AnthropicProposer` has not been run, and a repair
  sent as one more content block of the same turn has not been tried with a model. This package
  inherits that untried behaviour.
- **A person reads the model-written sections.** Code guarantees the figures, the cites, the
  bindings and the listed words only. The word lists and the frames are lists. The false-pass and
  false-reject rates of the 17 word classes are unmeasured on real drafts. False rejects are
  expected: a second unsigned figure after `or` or `and`, the from-to form with a period between the
  figures, a sentence with no figure and `than` beside a range entry are refused for no safety
  reason, and the prompt asks for one figure to a fact.
- **The free-text action cannot be proved safe.** It is checked by the gate, the cites, the event
  frames and the word lists, and a list of words cannot read a ground. The order rule is the only
  protection: `Revert iOS 3.4 for iOS players, the point where the iOS fall starts` is a causal
  claim in other words and is allowed (a tested fact, battery row A1). A stricter gate, closed while
  the rival fits, was declined: condition 7 asks for a sentence recommending the reading of every
  rival, and does not read the cause.
- **The parameters are proposals with no source**, tested on planted inputs only: the 14 values
  and 6 lists of the Parameters table, the onset rule, the `24h` cell-day rule, the fit rules and
  their floors, the registered lists and the premise's name matching.
- **The printed smallest p of the usual range is exact only for exchangeable changes**: it is not a
  false-alarm rate. The onset is a timing aid, never a test: it exists in series with no change and
  can precede the event it is read against. No pointing label is a test: the frames say when and
  how often by chance, never why.
- **No real data has been used**: every export is synthetic, and the shapes of real exports (lag,
  definitions, crossed dimensions), and real retention exports above all, are unknown. The reader
  contracts are proposals. The premise step's recall is unmeasured: its answer is accepted only as
  verbatim quotes.
- **Retention intervals are binomial noise only.** Multiplicity under dependent looks is not
  established: no adjusted decision is made on a rank p, and Bonferroni covers only the intervals
  of retention segments.
- **The example sentences are counted as 164**, the distinct records of the contract's example
  tables; the contract's own count is 165, and the one example that its tables do not print as a
  cell was not identified.
- **The independence tests read import statements and text, and nothing that runs.**
  `tests/test_independence.py` refuses, in `src` and `tests`, an import of Referee, numpy, scipy or
  yaml, a name of slice 1 beyond the nine of "Imported names" (in a function too) and an assignment
  to a slice 1 module; it refuses the lab's name, in any letter case, in `src`, in every file under
  `tests/`, in the project file, the README and the examples. It does not see an import made at
  run time (`importlib`, `__import__`, a name put together as a string), and `import anthropic` is
  checked only by the load of `analyst_iv.proposers` with the SDK blocked, not in this package's own
  modules. That the README lists the names that the code imports is not tested.
- A file adapted from slice 1's plan tree (the tree that slice 1's plan builds, commit d9a6907, not
  on main) is not compared with slice 1 afterwards: a later fix there is not detected. Its first
  lines name the origin and say what is kept, adapted, left out or new. Nothing delivered checks
  those lists: a tool used while the package was built did, and it is not delivered because the
  tree that they name is not in the repository.
- Game-domain knowledge (what "active" means, store featuring, the live-ops calendar, payday) and
  metric semantics (distinct counts across segments, an attribute that migrates read as a mix
  shift, late data under-counting recent days) enter only through the inputs.

## Limits

- **The Word reader** reads the paragraphs and the table cells of the body, one fact for each (a
  tab or a line break is read as a space, and a content control is read through). It refuses a file
  with tracked changes, and a file with text marked hidden directly on a run or a paragraph mark
  (`w:vanish`, `w:specVanish`, `w:webHidden`), because its text would depend on how it is viewed.
  Text hidden through a style, white or tiny text, and the text of a text box inside a paragraph are
  not looked for and may be read. It does not read headers, footers, comments, equations or pictures
  (pictures are counted, not read). It was run on hand-built files only, not on files written by Word.
- **A paragraph of a text brief is a fact with its text only.** A paragraph that is only a number in
  a format the figure reader does not read (for example `1,5`) is not refused at the door, and a lone
  number has no value: the premise reads figures from the quotation itself.
- **A text brief is not refused for the number of its paragraphs.** One of 400,000 one-letter
  paragraphs (1.2 MB) is read and numbered before the size of the ledger is looked at; in one run
  it took about 9 seconds and about 860 MB, wrote a 90 MB `diagnosis.json` and ended with status 5,
  the question being that the ledger renders to 18 million characters against a limit of 400,000.
  A file is capped at 20 MB at the door.
- **A retention file with many segment values** is refused by its reader, before anything is
  computed: its segment columns may hold 60 distinct values together (`all` is not counted), and a
  file with more is refused with the column that holds the most and the limit. The ledger holds
  figures for every segment value, so about 70 fill its 400,000 characters whatever the columns, and
  the computing before that check grows with the square of the values (in one run 2,400 values in a
  column took two minutes and ended with status 5). A table within the limit can still be too large
  (60 values over six weeks of install days are); the question then names the retention table and
  what it holds.
- **Figures in a sentence** are read as written: a comma decimal is not read (`1,5` is the figures 1
  and 5); a range written with `to` is two exact figures; a hedge is attached to the figure it
  stands next to, through emphasis marks, quotes, brackets, commas and dashes, and with another word
  between them it is not; a name such as `RES-001`, `x1000` or a 90-day period keeps its digits; a
  minus separated from its digits by a space is a dash.
- **Windows** are 7 days (week over week) or 1 day (a day against the same weekday a week earlier);
  the base is always the same window a week earlier. The usual range needs at least four earlier
  changes and says "cannot be judged" below that; the onset needs 42 days.
- **Lifecycle** is offered for a day pair, or on weekly distinct players; not on a week-over-week
  mean (the report says why) and not for a retention headline. It is total-only: the players file
  has no segment column.
- **Not built:** SQL (a later step, read-only), a semantic layer, Excel, the dashboard image and its
  reader, wide-form retention, Word and Markdown tables as data, events in prose, months, quarters
  and year over year, per-segment funnels, crossed retention exports, per-segment mix terms, a
  one-row-per-player players file, a UI, connectors, forecasts, a search of all dimensions for the
  largest contributor.

## Imported names

This package imports nine names from slice 1 and nothing else: `__version__`, and eight names of
its module `proposers`. One module on each line, then its names:

```text
analyst_iv: __version__
analyst_iv.proposers: AnthropicProposer DEFAULT_MODEL Proposer ProposerError ReplayProposer Request Response text_block
```

Not imported: slice 1's ledger, its Word reader, its checks and its report. This package owns seven
modules that slice 1 does not have (`errors`, `vocab`, `readers/text`, `readers/docx`, `problems`,
`fence`, `repair`) and its own `ledger`, and the files that it adapts from slice 1's plan tree say
so in their first lines. A test refuses a tenth name of slice 1 in `src` and `tests`. With
`referee`, `numpy`, `scipy`, `yaml` and the SDK blocked, `analyst_iv.proposers` still loads (a
test); the SDK is imported only when the live model is called. This package never assigns to an
attribute of a slice 1 module.

## Named and never computed

These are named so that no report is read as having done them. None is computed in version 1: no
entry, table, check or sentence holds the result of one. The last item is the only kind of design
that could support "caused", and code prints beside a typed check of that kind what data it would
need.

- interrupted time series
- difference in differences
- synthetic control
- structural time series (CausalImpact)
- STL and control charts
- the weekday-matched band with backtest coverage and a 95% label on the usual range
- a step against the weekday baseline with placebo dates
- Holm and Benjamini-Hochberg
- annual seasonality and holidays
- tracking and bot audits
- break location by install day against calendar day
- a history-based dispersion check for retention
- a last-day-shape check
- Kaplan-Meier
- a rollback, holdout or ramp (the only designs that could support "caused")

## Decisions

The owner's decisions that shaped version 1.

| Decision | Choice |
| --- | --- |
| Scope and independence | Three slices, each complete, built in order: the model drafts and code verifies. A test guards behaviour, and as little is kept as can be. Nothing is imported from the lab's own package. |
| Input | Files first. Read-only SQL is a later, separate step. |
| Depth | Where it moved: code decomposes the change by the dimensions given, and with enough history checks whether the move lies within normal variation. Why-candidates appear only as hypotheses with the check that would test them. No causal wording. |
| Metric kinds | Additive, ratio and retention with cohorts. Retention can also be what moved (`headline: retention`). Relations, the contrast, the gate and product actions exist only for an additive headline on 7-day windows. |
| Size of version 1 | The core, a change log and lifecycle accounting of players. The change log is read for every metric kind. |
| Package | A separate package, `analyst_iv_diagnose`, that uses slice 1 as a library: the nine names under "Imported names". |
| Reuse | Files that slice 1 on main does not have are adapted from slice 1's plan tree, each written whole with its origin named in its first lines. Slice 1 is not edited. |
| Who writes | The model writes every section and code verifies it; code also prints tables. No section is rendered from templates in place of model sentences. |
| Recommendations | Next checks and product actions, only behind the gate and never as the consequence of a cause: typed tests, and free-text actions in the model's own words checked by the gate, the cites, the frames and the word lists only. |
| Build order | Eight steps, with a cut line after the fourth: a verified diagnosis for additive and ratio metrics with next checks, and no change log, lifecycle, retention or product action. All eight steps are built; the live run is the last. |
| Input contract | Long-form CSVs, ISO periods and a header block; no model mapping. The cost falls on the analyst who prepares the files. |
| Lifecycle basis | A day against the same weekday a week earlier, or weekly distinct players; not a week-over-week mean. |
| The product-action gate | Kept as designed: condition 7 asks for a sentence recommending the reading of every rival the data do not rule out. The stricter variant, closed while the rival fits, was declined. |
