## Task T37 — README, the root README row and three shell checks

**Why.** The package has no README, so nothing in its folder says what it is, that it was built and tested offline only and has never called a model, how to install it beside slice 1, what each input flag reads, what stands in for the model in the tests, what a live run sends to the provider and what is not verified; and the root README, which lists the projects of the repository in a table, in the sentence that points to their READMEs and in the first bullet of how the repository is organised, does not name it. This task writes the README (design 12, and design 15 for what is not verified; contract 2.1 and 2.2 for the roles, the flags and the header keys) and puts the project in those three places of the root README. Three of its lists can drift from the code with no test failing: the README's list of the nine names that the package imports from slice 1 (design 3; `tests/test_independence.py` refuses a tenth name in `src` and `tests`, and does not read the README), the methods that the report names and never computes (contract 9.6), and the three places of the root README. A test that read the prose of a README would only repeat it, so the guard is three shell checks of one command each, run here and not committed: each reads one list and fails when the list and its source differ. The risk is low, since no code changes; the whole suite is run last, because `tests/test_independence.py` scans the README for the name of the lab's package.

**Files.**
- Create: `analyst-iv-diagnose/README.md`
- Modify: `README.md`

**Depends on.** T36 (the last task that changes code: the package that the README describes, its command, its exit codes, its report and the tests that it names).

### Step 1 — write the failing tests

This task adds no test file: a test that read the status of a README would only repeat its prose, and nothing in the lists below can be guarded by one that is not a check of the list against its source. The README prints no count of tests, of rule rows or of forms, because nothing reads such a number and it goes stale with the next test; `tests/test_completeness.py` pins the rows and the forms. Each check is one shell command that reads a list and its source and prints what it counted, so that a failure names the difference. The commands are typed once, in Step 2, where they are run.

| Test | Guards | Missed without it |
| --- | --- | --- |
| Check 1: the README lists the names that the code imports | Every line of the README that begins with a module of `analyst_iv` and a colon is read as pairs `module:name`, and every `from analyst_iv… import` in `src` is read the same way (with `ast`); the check prints the two counts and each pair that stands on one side only, and fails unless the sets are equal. The nine names are `__version__` and the eight of `analyst_iv.proposers`. The check reads `src` only, because the test `tests/test_independence.py` already refuses a name beyond the nine in `src` and in `tests`; what it adds is the comparison with the README. | A listed name that the code does not import, or one of the nine that the README leaves out: the README would state a narrower or a wider dependence on slice 1 than the package has. (A tenth import is not missed: the suite refuses it.) |
| Check 2: the README names each method of contract 9.6 | The section of the README under `## Named and never computed`, up to the next heading or the end of the file, is searched for each of the 15 methods of contract 9.6, without regard to case and with the leading article left out; the check prints each method that is missing and the count, and fails unless all 15 stand there. | A method dropped from the list, or the list moved out of its section: a reader would take the report to have done what it only names. |
| Check 3: the root README names the project in three places | `../README.md` is searched for the table row that links the folder and its README, the link to the project's README in the sentence that points to the READMEs, and the first bullet of how the repository is organised, which says that the project builds on `analyst-iv/` only; the check prints each place that is missing and the count, and fails unless all three stand. | A project that is built and left out of the table of the lab, of the sentence that links the READMEs or of the bullet that says what it depends on. |

### Step 2 — run them and watch them fail

**Check 1.**

```bash
# expect: fail
python -I -c "import ast,pathlib,re,sys;r=re.compile(r'analyst_iv(\.\w+)*');code={f'{n.module}:{a.name}' for p in pathlib.Path('src').rglob('*.py') for n in ast.walk(ast.parse(p.read_text())) if isinstance(n,ast.ImportFrom) and r.fullmatch(n.module or '') for a in n.names};f=pathlib.Path('README.md');doc={f'{m}:{n}' for m,names in re.findall(r'^(analyst_iv[\w.]*): ([^\n]+)',f.read_text() if f.exists() else '',re.M) for n in names.split()};print(len(code),'names imported in src,',len(doc),'listed in README.md');[print(x) for x in sorted(code^doc)];sys.exit(code!=doc)"
```

```text
9 names imported in src, 0 listed in README.md
analyst_iv.proposers:AnthropicProposer
analyst_iv.proposers:DEFAULT_MODEL
analyst_iv.proposers:Proposer
analyst_iv.proposers:ProposerError
analyst_iv.proposers:ReplayProposer
analyst_iv.proposers:Request
analyst_iv.proposers:Response
analyst_iv.proposers:text_block
analyst_iv:__version__
```

**Check 2.**

```bash
# expect: fail
s=$(sed -n '/^## Named and never computed/,/^## /p' README.md 2>/dev/null || true); set -- 'interrupted time series' 'difference in differences' 'synthetic control' 'structural time series (CausalImpact)' 'STL and control charts' 'weekday-matched band with backtest coverage and a 95% label on the usual range' 'step against the weekday baseline with placebo dates' 'Holm and Benjamini-Hochberg' 'annual seasonality and holidays' 'tracking and bot audits' 'break location by install day against calendar day' 'history-based dispersion check for retention' 'last-day-shape check' 'Kaplan-Meier' 'rollback, holdout or ramp'; n=0; for m; do printf '%s\n' "$s" | grep -qiF -- "$m" || { echo "not named: $m"; n=$((n+1)); }; done; echo "$(($#-n)) of $# methods named"; test "$n" -eq 0
```

```text
not named: interrupted time series
not named: difference in differences
not named: synthetic control
not named: structural time series (CausalImpact)
not named: STL and control charts
not named: weekday-matched band with backtest coverage and a 95% label on the usual range
not named: step against the weekday baseline with placebo dates
not named: Holm and Benjamini-Hochberg
not named: annual seasonality and holidays
not named: tracking and bot audits
not named: break location by install day against calendar day
not named: history-based dispersion check for retention
not named: last-day-shape check
not named: Kaplan-Meier
not named: rollback, holdout or ramp
0 of 15 methods named
```

**Check 3.**

```bash
# expect: fail
n=0; for p in '^| .`analyst-iv-diagnose/`.(analyst-iv-diagnose/) |' '^Start with the lab.*(analyst-iv-diagnose/README.md)' '^- .*`analyst-iv-diagnose/` builds on `analyst-iv/` only'; do grep -q -- "$p" ../README.md || { echo "../README.md lacks: $p"; n=$((n+1)); }; done; echo "$((3-n)) of 3 places name analyst-iv-diagnose in ../README.md"; test "$n" -eq 0
```

```text
../README.md lacks: ^| .`analyst-iv-diagnose/`.(analyst-iv-diagnose/) |
../README.md lacks: ^Start with the lab.*(analyst-iv-diagnose/README.md)
../README.md lacks: ^- .*`analyst-iv-diagnose/` builds on `analyst-iv/` only
0 of 3 places name analyst-iv-diagnose in ../README.md
```

This is the right failure. The README does not exist and the root README does not name the project, so each check fails on the list that it reads and counts none of what the README should hold: check 1 counts the nine names that `src` imports and none listed (it reads a missing README as empty, so that it prints the difference and does not stop on a missing file), check 2 finds none of the 15 methods, and check 3 finds none of the three places. A check that failed on a typing error or a missing file would say nothing about the lists.

### Step 3 — write the implementation

The README gives the status first (built and tested offline only, no live run), then how to install beside slice 1 and run (with what stands in for the model in the tests and what a live run sends to the provider: the paragraphs of the brief and the lines of the header, the text of the change log, the segment names and their figures, the closed schemas, and on a repair the previous answer and the problem lines, with the warning not to use it on files that may not be sent there), the flag, the file and the exit code of each input role, what the report holds, what is not verified, the limits, the imported names and the methods that are named and never computed. Two parts are written for the checks to read: the imported names stand in a fenced block of two lines, one module on each line followed by its names, and the 15 methods stand as bullets under `## Named and never computed`, the last section, which runs to the end of the file. The root README gets the project in its three places: a table row, the project's README in the sentence that points to the READMEs, and a clause in the first bullet that says the project builds on `analyst-iv/` only, installed from its folder first.

<!-- file: analyst-iv-diagnose/README.md -->
````markdown
# Analyst-IV Diagnose

Analyst-IV Diagnose is slice 2 of 3 of Analyst-IV. It is given a metric that moved between two
windows (daily active players fell 8% week over week, say) and the strict files an analyst has
prepared about it, and writes `diagnosis.md` and `diagnosis.json`: what moved, whether the move
lies outside the metric's own earlier changes, where it sits, which logged changes coincide with it
and when, and what to check next. The model writes every section; code recomputes every figure
written in digits, checks every sentence against an evidence ledger, prints the tables, the gate
lines and the limits itself, and drops what fails. It is advisory: there is no experiment, so the
data show where and when, never why, and no listed causal wording passes.

**Status:** built and tested offline only. **The live run has not happened.** No test and no
command of this repository has called a model, and slice 1's `AnthropicProposer`, which this
package would call, has not been run either; a repair sent as one more content block of the same
turn has not been tried with a model. What a model writes on these inputs, how often its sentences
pass the checks and how many repairs a run needs are not known.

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

No test calls a model, needs a key or opens a socket (a guard in `tests/conftest.py` closes both).
Every model answer in a test is a hand-written replay (slice 1's `ReplayProposer`, served from a
JSON file or from answers typed in the test) or a fake defined in the test; nothing records a live
answer, and the report says `replayed from hand-written answers`. `tests/test_completeness.py` pins
the number of rows of the rule files and of refused forms (the numbers are in the test, not here), so
that a row or a form that is dropped fails.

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

**What is sent.** A live run sends to the Anthropic API: the brief's paragraphs and the header's
lines, verbatim; the text of every change-log row, verbatim; every segment name with the figures
computed for it; the base names of the brief and header files; the closed schemas of the premise
and the draft answers; and, on a repair round, the previous answer and the problem lines. The
ledger of a draft call is at most 400,000 characters (about 70,000 for the synthetic case).
Untrusted text in message content reaches a prompt only inside a fenced block; segment and metric
names also appear as enum values in the output schema, where the checks, not the fence, bind them.
Slice 1's proposer sets the provider's fallback option to `default`, so after a safety decline the
provider may run the same request on a fallback model that it picks. Do not use it on files you may
not send there. `--no-model` and `--replay` send nothing.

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

## What is not verified

- **A person reads the model-written sections.** Code guarantees the figures, the cites, the
  bindings and the listed words only. The word lists and the frames are lists, and a list is not
  closed under inflection: a paraphrase that uses no listed word passes, and so do some inflected
  and hedged forms of a listed word (`culprits`, `effects of`, `owes to`, `it was due in part to`).
  The false-pass and false-reject rates of the 17 word classes are unmeasured on real drafts. False
  rejects are expected: a second unsigned figure after `or` or `and`, the from-to form with a period
  between the figures, a sentence with no figure and `than` beside a range entry are refused for no
  safety reason, and the prompt asks for one figure to a fact.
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
- **No real data has been used**: every export is synthetic and the repository holds no
  production, customer or employer data. The shapes of real exports (lag, definitions, crossed
  dimensions), and real retention exports above all, are unknown. The reader contracts are
  proposals. The premise step's recall is unmeasured: its answer is accepted only as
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
````

<!-- patch: README.md -->
```diff
--- a/README.md
+++ b/README.md
@@ -11,13 +11,14 @@
 | [`tracewright/`](tracewright/) | Tracewright: proposes the tracking a new feature needs (events, properties, data types and the reasons) from its design documents and the current tracking plan, and reviews tracking plans with deterministic rules | About 50%. Proposer, reviewer and Google Sheets input built and tested offline; not yet run against a live model or a real sheet. Next: a trial on a real document and a real sheet |
 | [`specwright/`](specwright/) | Specwright: drafts an experiment spec from a brief or a design document with a model; Referee's design rules and power plan check the draft, and a quote that is not in the document, a number without evidence, or approximate wording never becomes a value | Tested offline, and run against a live model on its seven synthetic example briefs (the API accepts the request; results in its README); never tried on a real plan |
 | [`analyst-iv/`](analyst-iv/) | Analyst-IV: reads an experiment's inputs and writes a readout whose every sentence cites evidence from Referee's review and is checked by code | Slice 1 of 3 built and tested offline; not yet run against a live model |
+| [`analyst-iv-diagnose/`](analyst-iv-diagnose/) | Analyst-IV Diagnose: reads the strict files of a metric that moved between two windows and writes a diagnosis of where it moved, whether the move is outside its usual range and which logged changes coincide with it; the model writes the sentences and code checks every figure, citation and listed word | Slice 2 of 3 built and tested offline; not yet run against a live model |
 
 The percentages are approximate, give or take 10 points: the share of each project's own milestones that are built, counting a milestone that is built but not yet verified (Tracewright's Google Sheets input) as half; Referee's narration layer, built and run with a model once on one synthetic report, is counted as done by the user's decision, an exception to that rule. They say nothing about effort or quality, and they move when a project's plan changes.
 
-Start with the lab's [README](analytics-lab/README.md), or go straight to its [getting-started guide](analytics-lab/docs/getting_started.md). The [Referee](referee/README.md), [Tracewright](tracewright/README.md) and [Specwright](specwright/README.md) READMEs show their status and how to run them.
+Start with the lab's [README](analytics-lab/README.md), or go straight to its [getting-started guide](analytics-lab/docs/getting_started.md). The [Referee](referee/README.md), [Tracewright](tracewright/README.md), [Specwright](specwright/README.md) and [Analyst-IV Diagnose](analyst-iv-diagnose/README.md) READMEs show their status and how to run them.
 
 ## How the repository is organised
 
-- `analytics-lab/`, `referee/` and `tracewright/` are independent projects, each with its own `pyproject.toml`, tests and virtual environment. `specwright/` builds on `referee/` (through a few pinned names) and `tracewright/` (its document reader and quote check), which are installed from their folders first. The lab also keeps its own scripts and `.gitignore`.
+- `analytics-lab/`, `referee/` and `tracewright/` are independent projects, each with its own `pyproject.toml`, tests and virtual environment. `specwright/` builds on `referee/` (through a few pinned names) and `tracewright/` (its document reader and quote check), which are installed from their folders first. `analyst-iv-diagnose/` builds on `analyst-iv/` only (nine names, listed in its README), which is installed from its folder first. The lab also keeps its own scripts and `.gitignore`.
 - `.github/workflows/ci.yml` is the single CI workflow. GitHub reads workflows only from the repository root, so each job's steps start inside its project's folder.
 - `SECURITY.md` is the reporting policy for the whole repository.
```

The diff is applied from the root of the repository with `git apply`.

### Step 4 — run the tests and lint and watch them pass

```text
$ python -I -c "import ast,pathlib,re,sys;r=re.compile(r'analyst_iv(\.\w+)*');code={f'{n.module}:{a.name}' for p in pathlib.Path('src').rglob('*.py') for n in ast.walk(ast.parse(p.read_text())) if isinstance(n,ast.ImportFrom) and r.fullmatch(n.module or '') for a in n.names};f=pathlib.Path('README.md');doc={f'{m}:{n}' for m,names in re.findall(r'^(analyst_iv[\w.]*): ([^\n]+)',f.read_text() if f.exists() else '',re.M) for n in names.split()};print(len(code),'names imported in src,',len(doc),'listed in README.md');[print(x) for x in sorted(code^doc)];sys.exit(code!=doc)"
9 names imported in src, 9 listed in README.md
```

```text
$ s=$(sed -n '/^## Named and never computed/,/^## /p' README.md 2>/dev/null || true); set -- 'interrupted time series' 'difference in differences' 'synthetic control' 'structural time series (CausalImpact)' 'STL and control charts' 'weekday-matched band with backtest coverage and a 95% label on the usual range' 'step against the weekday baseline with placebo dates' 'Holm and Benjamini-Hochberg' 'annual seasonality and holidays' 'tracking and bot audits' 'break location by install day against calendar day' 'history-based dispersion check for retention' 'last-day-shape check' 'Kaplan-Meier' 'rollback, holdout or ramp'; n=0; for m; do printf '%s\n' "$s" | grep -qiF -- "$m" || { echo "not named: $m"; n=$((n+1)); }; done; echo "$(($#-n)) of $# methods named"; test "$n" -eq 0
15 of 15 methods named
```

```text
$ n=0; for p in '^| .`analyst-iv-diagnose/`.(analyst-iv-diagnose/) |' '^Start with the lab.*(analyst-iv-diagnose/README.md)' '^- .*`analyst-iv-diagnose/` builds on `analyst-iv/` only'; do grep -q -- "$p" ../README.md || { echo "../README.md lacks: $p"; n=$((n+1)); }; done; echo "$((3-n)) of 3 places name analyst-iv-diagnose in ../README.md"; test "$n" -eq 0
3 of 3 places name analyst-iv-diagnose in ../README.md
```

Each check passes and prints the counts that it compared: 9 names listed and 9 imported, 15 of 15 methods named, 3 of 3 places in the root README. The whole suite and the linter are the last command; they run `tests/test_independence.py` over the new README (it names neither the lab's package nor an import of another project), and the output is not quoted, since it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **23 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. 21 were refused by at least one test and 2 were refused by no test; the 2 are listed below with the reason given for it.
The changes are to the names that the README lists (one dropped, one added that the code does not import, the module of the eight names changed, the line of `__version__` deleted, a name misspelt, `__version__` listed under the wrong module) and to a copy of `src` (a tenth import, `text_block` no longer imported, a star import, a package imported as a name); to each of the 15 bullets of the named list, deleted one at a time, to the heading of the list renamed, to a method moved out of the list and to a method misspelt; and to the root README (the row, the link and the bullet each deleted, the folder misspelt, the link to a file name in lower case, the bullet naming `referee/` as what the project builds on, the link without its slash).

Two changes are refused by no check. A method written in lower case (`holm and benjamini-hochberg`) still counts as named, on purpose: check 2 compares without regard to case. A status that says the live run happened is read by no check: a test that matched that prose would only repeat the README, and the status is the sentence that a reader must read.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/README.md README.md &&
  git commit -m "docs(analyst-iv-diagnose): add the README and name the project in the root README"
)
```

**Limits.**
- The live run has not happened and the README says so; no check reads that sentence, so nothing fails if a later change makes it untrue.
- Only three lists of the README are read by a check. Its flags, its exit codes, its descriptions of the report and its account of what a live run sends to the provider are written from the code as it stands and are not compared with it. It prints no count of tests, rule rows or forms; `tests/test_completeness.py` pins the rows and the forms.
- The three checks are not part of the suite: a README that lists a name that the code no longer imports, or leaves out one that it imports, fails check 1 only when someone runs it, and no test fails. A tenth name is another matter: `tests/test_independence.py` refuses it, in `src` and in `tests`, but only as an import statement (not an `importlib` or `__import__` call).
- The figures of the large text brief (about 9 seconds, about 860 MB, a 90 MB `diagnosis.json`, status 5) come from one run on one machine.
- The Word reader was run on hand-built files only, never on a file written by Word.
- The README counts 164 example sentences; the contract's own count is 165, and the one that its tables do not print as a cell was not identified.
- The offline demo of the README was run once as written, on the synthetic case; it is not part of the suite.
