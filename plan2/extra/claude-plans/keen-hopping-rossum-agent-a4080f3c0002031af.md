# T18 plan: Check 1 (evidence) and the rule-row harness

**State: nothing is built.** Plan mode was on for the whole session, so I made no edit, ran nothing that
changes a file, and wrote no journal line, red-run file, mutation file, section or result file. Everything
below comes from reading code, the committed contract and the earlier attempt's two files. Nothing in it
has been run. The build starts when plan mode is lifted. The task is not complete, so the chat is not
renamed.

Abbreviations. P = `/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2`.
SB = `P/sandbox/analyst-iv-diagnose` (the project). Slice 1 = `P/sandbox/analyst-iv` (read only).
Full task text, saved by the earlier attempt: `P/work/T18/task_text.txt`.

## 0. What is on disk now

| Path | State |
| --- | --- |
| `SB/tests/recipes.py` (308 lines) | Earlier attempt. Never run by a test. Keep, with the changes of 3.3. |
| `SB/tests/data/rules/evidence.json` (4 records) | Earlier attempt. Never run. Check against the oracle export (3.4). |
| `P/status/T18.log` | Two lines (09:13:54Z, 09:40Z). No `T18.result.json`. |
| `verify_evidence.py`, `rules_harness.py`, `test_rules.py`, `test_harness.py`, `test_verify_evidence.py`, `T18.red.txt`, `mutations.json`, `T18.tpl.md`, `T18.md` | Do not exist. |

## 1. What T18 delivers

- Check 1 (rule D1): ids and cites, the text caps (400; 500 for a `coincides` sentence in frame F4; 650 for
  a product action), at most 16 cites, a cited id that exists and is not withheld, the Conclusions cite
  rule, and every id written in the text is in `cites`.
- The rule-row harness: a JSON row becomes a typed sentence through the draft JSON path, a fixture is
  built by name, every check module that exists runs in the contract's order, and the row's verdict is read.
- 4 of the contract's 165 example sentences pass after T18: #1 D1 Pass, #2 D1 Fail (cites nothing),
  #3 D1 Fail (text over the cap), #4 D1c Pass. Battery rows: 0 of 9.
- Oracle differences 17, 19, 21 are written from the contract text: conclusions cite only ids cited in
  what_moved, range, where, coincides; the whole problem code is asserted
  (`f"{p.code} {p.message}".startswith(row.why)`); the tier entry belongs to the fixture `tier` only.
- Files: create `src/analyst_iv_diagnose/verify_evidence.py` (copy of slice 1's, adapted),
  `tests/rules_harness.py`, `tests/recipes.py`, `tests/test_rules.py`, `tests/test_harness.py`,
  `tests/test_verify_evidence.py` (copy of slice 1's, adapted), `tests/data/rules/evidence.json`.
  Modify nothing that exists. No data file with case content is committed; case files are written to a
  temporary folder by `tests/case_data.py`.

## 2. Facts read from the code and the contract that bind the design

- `draft.py`: `Sentence` has the 14 fields; `distinct_cites` is the first 16 distinct cites; check 1 reads
  `cites` as written, every other rule reads `distinct_cites`. `parse_report(text, closed)` takes JSON
  `{"sentences": [ ... ]}`, each object with exactly the 14 keys (`expect` is an object with the six keys
  metric, segment, relation, within_days, share_percent, duration_weeks; `age`, `within_days`,
  `share_percent`, `duration_weeks` are strings; `none` stands for unused), assigns ids `S1..` by answer
  order, and raises `AnswerError` for a value outside the closed sets. `closed_sets(ledger, header, gates,
  has_brief=True)`; `ClosedSets.actions` is only what the gates allow, so the harness widens it with
  `dataclasses.replace(closed, actions=gates.ACTIONS)`.
- `parameters.py`: `MAX_CITES = 16`, `TEXT_CHARS = 400`, `TEXT_CHARS_F4 = 500`, `TEXT_CHARS_ACTION = 650`.
  `draft.first_lines`, `draft.MAX_PROBLEM_LINES = 20`.
- Committed D1 rows: Pass "Daily active players changed by -7.99% week over week." (what_moved, cites
  `movement.change_pct`); Fails "cites nothing" and "text over the cap" (eight copies, 439 characters).
  D1 (conclusions): a Conclusions sentence cites only ids that a sentence of sections 2 to 5 of the same
  draft cites; its Fail is row #5 ("The change log lists 6 events.", cites `coverage.events_listed`).
- Row #5 cannot run at T18: the `coverage` family does not exist before the change-log tasks. The plan puts
  it in `events.json` at T27, and T27 says so. `evidence.json` holds #1 to #4 only. Row #155 carries the
  other D1 phrase, "D1 too many cites" (18 cites, fixture `lean`), and runs later.
- The stub docstring says "fit the section". The committed D1 rule has no such clause (the family a
  section may cite is the binding check's), so check 1 leaves it out.
- `cli.build_parser()`: `_ROLE_FLAGS` is header and breakdown only; `--out` is required. A role flag exists
  when `["diagnose", "--out", "x"]` parses and `role in vars(ns)`.
- `diagnose.prepare(DiagnoseRequest(paths=..., current=None, base=None, no_model=True, max_repairs=2),
  PremiseQuotes(...))`; `Computed` has no `events` yet. The case's quotes (typed in the harness, never
  imported from a test module): size and direction "fell 8% week over week", segment "iOS looks worst", cause
  "the new tutorial that shipped in iOS 3.4 caused it", other metric "D1 retention also looks down", all in
  brief paragraph 2 (paragraph 1 is the title).
- Slice 1's `verify_evidence.py` has 17 top-level definitions: `_ID_IN_TEXT`, `_PLAIN_ID`, `_AS_E`, `_ids`,
  `_plain`, `_written` (6, kept byte for byte), `_cites`, `check_evidence` (adapted), and nine that go
  (`_WITHHELD_FIGURE`, `_WITHHELD_ESTIMATE`, `_UNADJUSTED`, `_ESTIMATE_SECTIONS`, `_TEST_WORDS`, `_trust`,
  `_adjusted`, `_images`, `_reasons`). The task entry says 6 kept, 3 adapted, 8 dropped, 1 new; the header
  states what the files really are.
- Slice 1's `test_verify_evidence.py` collects 57 cases (V1 35, V3 6, V4 4, withheld 2, left-out 4, six
  single tests). About 28 read `from_image`, `label`, `test`, the adjusted twin or a Referee run and go.
  The entry's "32 stay, 4 adapt, 21 go" does not match the file; the section reports the real split.

## 3. Design

### 3.1 `src/analyst_iv_diagnose/verify_evidence.py`

Header: `# copy: analyst-iv/src/analyst_iv/verify_evidence.py`, then `# same:` (the six kept names) and
`# adapted:` (`_cites`, `check_evidence`) lines with the hash8 of slice 1's definition, computed with
`definitions()` and `digest()` of `tests/test_copy_drift.py`. No docstring or comment cites a section
number of the design, the contract or the plan.

Imports: `ENTRY_ID, Ledger, is_entry_id` from `analyst_iv.ledger`; `Problem` from `analyst_iv.problems`;
`MAX_PROBLEM_LINES, DraftReport, Sentence, first_lines` from `analyst_iv_diagnose.draft`; `MAX_CITES,
TEXT_CHARS, TEXT_CHARS_ACTION, TEXT_CHARS_F4` from `analyst_iv_diagnose.parameters`.

`check_evidence(report, ledger) -> tuple[Problem, ...]`: one `Problem(code="D1", where=sentence.id,
message=...)` per fault, sentence by sentence, in the order cites, text cap, conclusions. A message never
prints the sentence's text, and never a withheld entry's text or value. The harness reads the words a
message starts with:

| Fault | Message starts with |
| --- | --- |
| no cite | `cites nothing` |
| a repeat (once per id list) | `cites repeats E1, E3; list each entry once` (slice 1's words) |
| more than 16 distinct cites (nothing else is said of such a list) | `too many cites` |
| a cite that is no ledger id (`e3`, `E03`) | `'e3' is not a ledger id; ...` (slice 1's words) |
| a well-formed id the ledger lacks | `cite not in the ledger: E99` |
| a withheld entry | `withheld: E5 is withheld, so its figure is not printed and not cited; ...` |
| an id written in the text and not cited | `E7 is written in the text but is not in cites; ...` (slice 1's words) |
| text over the cap | `text over the cap: N characters, at most CAP for this sentence` |
| a conclusions cite outside sections 2 to 5 | `conclusions cite E3; no sentence of what_moved, range, where or coincides cites it` |

Caps. `650` when `sentence.action in ("run_check", "product_action")`; else `500` when
`sentence.kind == "coincides"` and the text matches `\bis one of \d+ listed events\b` (frame F4); else
`400`. A problem when `len(text) > cap`. Whether the frame is well formed is the binding check's, not
this one's.

Conclusions. `supported` is the union of `distinct_cites` over the sentences of what_moved, range, where
and coincides (the premise, reasons and recommendations do not count; the order of sentences does not
matter). A `conclusions` sentence's own `dict.fromkeys(cites)` minus `supported` is listed with `_ids`.

The cites rule is slice 1's `_cites` with the Referee branches removed: no `test` field, one neutral
withheld message, `MAX_CITES` of the project, and `first_lines(found)` at the end.

### 3.2 `tests/rules_harness.py` (a helper, no test inside)

Public names, fixed at build time:

- `KEYS` (the 20 keys), `ORDER = ("evidence", "figures", "binding", "claims", "gates", "reasons")`,
  `RowError`, `Fixture(prepared, ledger, gates, closed)`.
- `load_rows()`: every `tests/data/rules/*.json` in file-name order, each a JSON list; a battery row has
  one more key, `battery`.
- `fixture(name)`: cached once per process. `case`: `prepare(case_request(files), CASE_QUOTES)` (about 15 s
  with the case files). A data recipe: the files of `recipes.DATA[name]()` through the same path. A ledger
  recipe: its base fixture's ledger through `recipes.apply`, then `compute_gates(ledger_without_gates,
  header, events=getattr(prepared.computed, "events", ()), has_brief=True)`, `gate_facts`, and
  `closed_sets` again on the edited ledger.
- `case_request(files, needs)`: header, brief and breakdown always (the harness builds a
  `DiagnoseRequest`, so the flag `--brief` of a later task is not needed); changelog, players and
  retention only when `build_parser()` has the flag. A recipe whose `needs` role has no flag raises
  `RecipeError`: it never runs as the plain case.
- `typed(row, fx) -> (DraftReport, sentence_id)`: location cites resolve to ledger ids (a computed entry's
  `location`, or `brief.md, paragraph N` to the parsed paragraph entry; an unresolved cite is a `RowError`,
  never a problem of the sentence); `prior` (4-tuples [action, cause_kind, check, segment]) and `others`
  (cites of other kept sentences) become sentences written BEFORE the row's own sentence; a prior marked
  `dropped` is left out (the checks read the final kept set); the answer is written as JSON and goes
  through `parse_report(text, replace(closed, actions=ACTIONS))`, so an enum value outside the run's closed
  sets is an `AnswerError`, not a pass. The row's sentence is the last, so its id is `S{n}`.
- `checks(find=importlib.util.find_spec)`: the checks whose module `analyst_iv_diagnose.verify_<name>`
  exists, in `ORDER`, each called with its own arguments (evidence: report, ledger; figures: + closed;
  binding: + closed; claims: + closed, gates; gates: report, ledger, gates; reasons: + closed, gates).
  None found is a `RowError` (a row must never pass because nothing ran).
- `run(row) -> list[Problem]`: the problems whose `where` is the row's sentence.
- `judge(row, problems) -> str`: `""` when the verdict holds. A Pass row with any problem, or a Fail row
  with no problem for which `f"{p.code} {p.message}".startswith(row["why"])`, returns a message.

Decision to confirm: the verdict reads the problems of the row's own sentence. `prior` and `others`
sentences are stand-ins for the state the row describes (honest earlier sentences need entries that later
tasks create), so a problem that a check finds in a stand-in does not decide the row. The task text reads
"a Pass row passes when no existing check gives a problem". Strict reading costs 22 rows honest stand-ins.

### 3.3 `tests/recipes.py` (changes to the earlier attempt)

- `apply` raises `RecipeError` when a put targets a family the ledger lacks (so `installs_up`,
  `installs_small`, `rise` and `weekcohorts` cannot pass for the wrong reason before their entries exist),
  and inserts a new entry after the last entry of its family. A remove that matches nothing still raises.
- Delete `say` (nothing needs it). Keep the docstring honest about the gate recompute.
- Data recipes: `partial_failed`, `noretention`, `tier` run at T18; `daypair`, `retention6w`,
  `campaign_logged` carry `needs` and raise until their flags exist.
- Values of the nine ledger recipes are typed from the committed fixtures table; compare them with the
  oracle export `ledger_fixtures.json` once, by hand, during the build (T34 and T35 later compare `ratio`,
  `weekcohorts`, `installs_up` and `installs_small` with real runs).

### 3.4 `tests/data/rules/evidence.json`

Four records with the 20 keys. Build step: compare them with rows 1 to 4 of
`P/ground/oracle-reuse/data/examples.json` key by key (a throwaway script, not committed). The sentence of
#3 is the Pass text eight times (439 characters); #4's `others` is the cite of #1.

## 4. Tests (each guards something; the table of Step 1 is made from this)

`tests/test_rules.py`
1. `test_row` over `load_rows()`, ids `file:number:label`: `judge(row, run(row)) == ""`. Guards the four
   rows and every later row.
2. `test_every_record_has_the_keys`: exactly the 20 keys (plus `battery`). A later task's data file with a
   missing key would otherwise run on defaults.

`tests/test_harness.py` (parametrized; about 7 tests)
1. A value outside the closed sets (segment, kind) is an `AnswerError`; an unresolved cite is a `RowError`.
2. A location cite resolves to its ledger id; the brief cite resolves to the parsed paragraph.
3. `judge`: Pass with a problem (reported), Fail with none (reported), Fail with the right problem, Fail
   with the right words and the wrong code (reported; difference 19), a problem on another sentence ignored.
4. `prior` and `others` become earlier sentences; a `dropped` prior is left out.
5. Discovery: with an injected `find`, only existing modules, in `ORDER`; none is a `RowError`.
6. Ledger recipes: `short` edits in place, renumbers E1.., recomputes the gate entries; `lean` applies;
   `installs_up` (no installs family yet) and `weekcohorts` (a remove with no match) raise.
7. Data recipes: `partial_failed` withholds the headline change (a sentence citing it gets a D1 `withheld`
   problem through the real pipeline); `tier` has a `tier=2` own change of -3.10% and the case has no tier
   entry (difference 21); `retention6w` raises while the flag is missing.

`tests/test_verify_evidence.py` (copy of slice 1's, adapted; hand-made ledger and sentences, fast)
- Cites: nothing, unknown id, malformed ids, id written in the text and not cited (once, three times, id
  inside a word is prose, a token that is no ledger id is prose), a repeat, two repeats named once each,
  2,000 repeats said once, 16 distinct allowed, 17 `too many cites` and nothing else.
- Spellings of an id: three forms (lower case, full width, Cyrillic Ie) instead of nine. The folding is in
  `_plain`, which the drift test pins byte for byte, so six more forms test no new code.
- Caps: 400, 500, 650 at the cap and one over, and which sentence gets which (a `coincides` sentence
  without F4 stays at 400, F4 text in a `describes` sentence stays at 400, `investigate` stays at 400,
  `run_check` and `product_action` get 650).
- Conclusions: cites inside sections 2 to 5 pass; an id only a reason, a recommendation or the premise
  cites is refused; a later supporting sentence counts; only `conclusions` is subject.
- Withheld: refused, and the message holds neither the text nor the value of the entry.
- 5,000 repeated ids: `first_lines` and the "and N more" cut; the four left-out boundary cases (19, 20,
  21, 40 written ids).
- Three faults in one sentence give three problems, in sentence order; honest sentences of every section
  give none.

## 5. Order of work (strict test-first)

1. Restart check: read `P/status/T18.result.json` (absent now); append one journal line per step.
2. Write the five test files, `evidence.json` and the changes of `recipes.py`, plus `rules_harness.py`
   (a test cannot import what is missing; the harness is a test helper). Journal: tests written.
3. Red run, saved: `cd SB; export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true;
   .venv/bin/python -m pytest tests/test_rules.py tests/test_harness.py tests/test_verify_evidence.py -q
   2>&1 | tee P/sections/T18.red.txt`. It must fail on the missing module `verify_evidence` and on "no
   check module exists", not on a typo. Journal: red saved.
4. Write `verify_evidence.py` with its header. Green. `ruff check` on my six files only. Run
   `tests/test_copy_drift.py` once (it reads the new header). Journal: code, green.
5. Mutations (section 6), each restored and green again; write `P/work/T18/mutations.json`
   (`change`, `caught_by`, `caught`). Journal: mutations.
6. Cuts: re-read the tests for duplicates; each cut is shown with a mutation that is still caught.
7. Write `P/sections/T18.tpl.md`, expand with `PLAN_PROJECT=analyst-iv-diagnose python3
   P/tools/embed.py`, lint with `P/tools/check_sections.py`; fix. Journal: section expanded.
8. Write `P/status/T18.result.json`, then return the same JSON.

## 6. Mutations planned (the real list comes from the runs)

Check 1: `>` to `>=` on the cap; one cap for all sentences; F4 cap for every `coincides` sentence; F4 cap
for a non-`coincides` kind; 650 for `run_check` only; 650 for `investigate`; drop `cites nothing`; `>` to
`>=` on 16; count cites as written instead of distinct; drop the repeat refusal; drop the unknown-id
branch; drop the withheld branch; print the entry's text in the withheld message; drop the
written-id check; supporting sections wider or narrower (premise or reasons in, coincides out); the
conclusions rule on every section; only earlier sentences count; code `D1` to `D2`; a changed message
start; no `first_lines`.
Harness and recipes: Fail row passes with no problem; Pass row accepted with a problem; code ignored in the
match; no widening of the actions; a cite resolved to the wrong id; discovery of a missing module or in the
wrong order; no gate recompute; a remove that matches nothing ignored; a wrong tier balancing value;
`partial_failed` header edit dropped.

## 7. Section skeleton (`T18.tpl.md`)

Heading `## Task T18 — Check 1 (evidence) and the rule-row harness`; Why; Files (create list); Depends on
T10, T16, T17; Step 1 table (Test, Guards, Missed without it) then FILE markers for `evidence.json`,
`recipes.py`, `rules_harness.py`, `test_rules.py`, `test_harness.py` and a COPY (or FILE) marker for
`test_verify_evidence.py`; Step 2 a CMD with `expect-fail`, INCLUDE of `T18.red.txt`, one sentence on why
it is the right failure; Step 3 two or three sentences of design and a COPY (or FILE) marker for
`verify_evidence.py`; Step 4 RUN of pytest on the three test files, RUN of `ruff check` on the six files,
a RUN that shows the four rows by id, then the CMD `python -m pytest -q && ruff check src tests`; Step 5
`@@MUTATIONS@@`, one paragraph of at most 150 words naming the kinds of change, and (only for a cut) one
paragraph of evidence; Step 6 the subshell commit with the six test paths, the source path and no
attribution trailers; Limits (what is unverified about the project only). The prose never says how the plan
was made and never cites CONTRACT.md by number.

## 8. Risks and open points

1. `prior` stand-ins. 22 rows use `prior`, none before T23. The stand-in is typed from the 4-tuple only
   (`predicts` none, a neutral text, no cites). If a later check reads a field the tuple lacks (`event`,
   `predicts`), that task must edit the harness, against "not edited again". Record it for T23 and T29.
2. Verdict scope (3.2). Needs the owner's confirmation.
3. The earlier `recipes.py` appended an entry at a missing location. The task says such a recipe raises.
4. The `tier` recipe (a third column `tier`, the digit-only value `2`, balancing cell Android/US so that
   the tier-2 daily totals give -3.10%) was probed in the earlier attempt but its result was not saved:
   run it again first.
5. Cost: `case` once (about 15 s with the case files), plus one `prepare` each for `partial_failed` and
   `tier`.
6. Slice 1 test accounting differs from the task entry (section 2). The plan states the counted numbers.

## 9. Result to report when the build is done

`green` and `ruff_clean` true, `collected_tests` from pytest, `examples_passing` 4 (the harness reads the
four rows), `red_confirmed` true, `quote_check_clean` from `check_sections.py`, `mutations` equal to
`mutations.json`, `cuts` with their evidence, `contract_changes` for the message vocabulary of
`check_evidence` (it was not fixed before), and `unverified`: no real model call, no case other than seed 44,
the nine ledger recipes not compared with real runs.
