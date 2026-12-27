# Analyst's IV Diagnose (slice 2): metric-movement diagnosis

Status: revision 8, for the plan. Date: 2026-12-02. **Depends on slice 1 as it is on main** (package `analyst_iv`: `__version__` and the module `proposers`, section 3; slice 1 is not edited); nothing below is installed, tested or put in CI before. **No decision is open**: the owner's answers are in section 2, every other choice is a default with its reason (section 16). Independent checkers read revisions 1 to 6; revisions 7 and 8 were checked by scripts only (section 15). The companion contract holds every closed list, parameter, word list, entry family and rule the plan builds from; this file says what is built and why and cites it by section ("contract 8.4"). Neither file links the other by name.

## 1. Goal

An agent that is given a metric that moved between two windows (for example daily active players fell 8% week over week) and the strict files an analyst has prepared about it, and returns **observations, reasons, conclusions and recommendations** that a person can check: what moved, whether the move lies outside the metric's own earlier changes, where it sits, which logged changes coincide with it and when, and what to check next. The model writes every section; code recomputes every figure written in digits (the asker's own only in the Premise, marked as the brief's), checks every sentence against the evidence ledger, and prints the tables, flags and limits itself.

No listed causal wording passes: there is no experiment, so the data show where and when, never why. A sentence that names an event may only use a closed list of frames, the Premise may name the asker's cause only inside a quotation, and a hypothesis has a fixed shape; the lists are still lists of words, so **a person reads the model-written sections**: code guarantees the figures, the cites, the bindings and the listed words only. A product action is recommended only behind a gate, never as the consequence of a cause and never unless, for each rival the data do not rule out, a sentence recommending its reading stands earlier in the report (the unlogged rival, a change in acquisition, above all; when a retention table shows that it fits, the gate line says so): as a typed test (`run_check`, its observation line written by code) or, by the owner's choice, in the model's own words (a free-text action, checked by the gate, the cites, the frames and the word lists only). The inputs are **strict files that the analyst prepares** (long-form CSVs, ISO periods, a header block); nothing is mapped by a model.

This is slice 2 of [Analyst's IV](../../../analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md), a **separate package** that uses slice 1's package as a library (section 3).

## 2. Decisions already made with the owner

Answered 2026-12-01, except the first row (2026-11-27) and row 12 (2026-12-02).

| Decision | Choice |
| --- | --- |
| Scope, architecture, tests, independence | Three slices, each complete, built in order. Model drafts, code verifies. A test guards behaviour; keep as little as possible. No import from `analytics_lab`. |
| 1. Input | Files first (2a). Read-only SQL later, as a separate step (2b). |
| 2. Depth | **Where it moved**: code decomposes the change by the dimensions given (segment contributions, rate against mix for ratio metrics, funnel steps); with enough history, a check whether the move is within normal variation; why-candidates only as hypotheses with the check that would test them; no causal wording. |
| 3. Metric kinds | Additive, ratio and retention with cohorts. Read as: retention can also be what moved (`headline: retention`; default 1); **relations, the contrast, the gate and product actions exist only for an additive headline on 7-day windows** (default 10). |
| 4. Size of version 1 | Core, a change log and lifecycle accounting of players (the largest of the three offered). Read as: **the change log is read for every metric kind** (printed by date, checked for definition and tracking changes), its relations, contrast and gate for an additive headline on 7-day windows only (default 10). |
| 5. Package | A separate package: folder `analyst-iv-diagnose`, package `analyst_iv_diagnose`, using `analyst_iv` (slice 1) as a library. |
| 6. Reuse path | **Adapt what slice 1 on main does not have** (section 3): slice 1 stays untouched, and only its module `proposers` and its `__version__` are imported (9 names); a file taken from slice 1's plan tree is written whole into this package and its first lines name the origin and what is kept; no file is copied from main. **Cost told: eleven files adapted from slice 1's plan tree (about 4,300 source and 9,000 test lines there, about 5,500 to 5,900 source lines after adaptation, section 13), and eight modules that main's slice 1 lacks (619 source and 616 test lines, section 3).** Not taken: changes to slice 1 on main (it stays untouched, so the ledger, the Word reader and the repair loop are this package's own). |
| 7. Who writes | **The model writes every section**, verified by code; code also prints tables (splits, flags, limits). No section is rendered from templates in place of model sentences. |
| 8. Recommendations | Next checks and product actions, only behind the gate and never as the consequence of a cause. **Round 4:** typed tests (`run_check`, observation line written by code) and, in addition, **free-text actions in the model's own words**, allowed when the gate holds and checked by the gate, the cites, the frames and the word lists only; a person reads every Recommendation (section 15). |
| 9. Plan shape | One plan for everything, with a cut line (section 12). |
| 10. Export form (round 4) | A strict file contract for version 1: long-form CSVs, ISO periods, a header block; no model mapping; the cost falls on the analyst who prepares the files. |
| 11. Lifecycle basis (round 4) | A day against the same weekday a week earlier, or weekly distinct players; not offered on a week-over-week mean (the report says why); summing the seven day pairs is a later addition. |
| 12. Product-action gate (round 5) | **Kept as designed** (the owner said "keep gate"): condition 7 asks, for every rival the data do not rule out, for a sentence recommending its reading, and does not read the cause; the stricter variant, closed while the rival fits, is declined (section 15). |

## 3. Independence and reuse

- **Precondition (build step 0).** Slice 1 is on main as it stands: package `analyst_iv`, 12 modules, 1,100 source lines, 101 tests; it is not edited. Each file adapted from slice 1's plan tree names that tree's commit (d9a6907) in its first lines; every count below is re-taken at step 0 (they come from a tree rebuilt from slice 1's plan at commit d9a6907, under Python 3.13; the pin is 3.12).
- **Install, once slice 1 is merged:** `pip install -e "../analyst-iv[llm]" -e .`, Python 3.12 (`requires-python = ">=3.12,<3.13"`). The sibling is installed first and not declared as a dependency, as Specwright does. **Referee is neither installed nor imported**; nothing is imported from `analytics_lab`; test data is written inside `analyst-iv-diagnose/`.
- **Imported** from `analyst_iv`, and nothing else: `__version__`, and from `proposers` the names `Proposer`, `ProposerError`, `Request`, `Response`, `text_block`, `ReplayProposer`, `AnthropicProposer` and `DEFAULT_MODEL` (9 names). With `referee`, `numpy`, `scipy`, `yaml` and `anthropic` set to `None` in `sys.modules`, `analyst_iv.proposers` loads (a test); the SDK is imported only inside `AnthropicProposer.propose`. Accepted: `--model` defaults to slice 1's `DEFAULT_MODEL`; slice 2 never assigns to an attribute of an `analyst_iv` module; a script lists every `analyst_iv` import of `src/` and `tests/` and refuses any name outside these 9. Slice 1's core is the shared base of the three slices.
- **Newly owned** (eight modules that slice 1 on main does not have, 619 source and 616 test lines): `errors.py`, `vocab.py`, `ledger.py` (entries with `text`, `file`, `location`, `withheld`, ids `E<n>`), `readers/text.py`, `readers/docx.py` (paragraphs and table cells of a Word file as facts; refuses tracked changes and hidden text; reads neither text boxes, headers, footers, comments, equations nor pictures; no python-docx), `problems.py`, `fence.py`, and `repair.py` (the repair loop over slice 1's `Proposer`: `Request.stage` is `mapping` or `draft`, the repair feedback is one more content block, no usage or token count exists). Seven of the eight derive from files of slice 1's plan tree.
- **Adapted from slice 1's plan tree** (eleven files, none of them on main), each written whole, with its tests adapted from slice 1's (not every case is kept). In slice 1's plan they reach Referee through `gates.py` and `referee_bridge.py`, or hard-wire experiment content:

| File of slice 1's plan tree (lines) | Diff from it, in one line |
| --- | --- |
| `draft.py` (444) | Sections, labels and claim enum replaced by the typed sentence of contract 7 (fourteen fields); `gates` import retargeted to slice 2's; new prompt; a cap per section, not 40 in all. |
| `verify.py` (87) | Composes the six checks; the closed name sets of the run replace `arms`. |
| `verify_evidence.py` (181) | D1 kept and the Conclusions rule added; the CUPED-twin clause, V3 (images) and V4 (`supported`) removed. |
| `verify_figures.py` (347) | D2 and D4 kept; arm-name masking becomes period tokens, held names and the age token; magnitude after a direction word; one unit for an interval; the figures of a frame read in their slots; parsed figures only in the premise. |
| `figures.py` (694) | The eight experiment nouns of contract D2 deleted from `_EXEMPT` and `_PARTS`, and the `95% interval` alternative; `one` and `two` before one of 21 counted nouns are quantities in words; the rest kept. |
| `verify_claims.py` (800) | Engine kept (look-alike letters, windows, `_used`); the V5, V7, V9 lists and their `Gates` reads replaced by the word classes of contract 8.4, the event frames, the loose range phrases and the lemma tables. |
| `report.py` (1,193) | Core kept (escaping, entry cuts, provenance, attempts, atomic write, V8's final-text check); Referee sections replaced by the eight sections and the printed tables; files `diagnosis.md`, `diagnosis.json`. |
| `inputs.py` (237) | Door kept (all or nothing, file names, caps, phases); the CSV branch becomes a table of flag to reader; images and the picture phase dropped. |
| `readers/csv.py` (257) → `readers/table.py` | `Table` kept as written; strict row reading written new, without the 100-row cap and id-column classification (about 70 lines). |
| `mapping.py` (1,320) → `quotes.py` | Only `quote_in`, `_normalise`, `sentences_holding`, `scrubbed`, `object_schema`, `TEXT_SCHEMA`, `MIN_QUOTE_CHARS` and their regexes (about 120 lines), for the premise. |
| `cli.py` (172) | `diagnose` command, one flag per input role; Referee refusal removed. |

  **About 4,300 source lines** (4,290: `Table` counted as 15, the quote functions as 120) and **about 9,000 test lines** (8,980: the owner's 7,900 plus `test_figures`' 1,080; the nine test files of slice 1's plan tree are 9,186 lines whole) are adapted, with `conftest.py` (network and environment guard; main's `conftest.py` has none) and `schemas.py` (the API's JSON-schema subset every model schema must pass) written whole.
- **Origin named, not tracked.** A file adapted from slice 1's plan tree is not compared with slice 1 afterwards: a later fix there is not detected. The first lines of each file name its origin and say what is kept as written, adapted, left out or new; a script run in the gate (`check_headers.py`) checks that every name listed as kept is a definition with the origin's text and that the other names are as stated. CI runs slice 2's job on any change under `analyst-iv/`.
- **CI**, in the commit with the first code and after the last job of main's `ci.yml` (main has no job for slice 1): job `analyst-iv-diagnose-quality-gate`; filter output `analyst_iv_diagnose`; filter `^\(analyst-iv-diagnose\|analyst-iv\)/`.

## 4. Inputs

One file per role, named by a flag; nothing is classified by guessing; the door is all or nothing (section 10). Forms, columns, keys and limits are in contract 2. The roles: the **run header** (everything the run must know; a missing key is a question; a file of its own or the top of the brief); the **brief** (**the premise only**, quoted, the quote checked by code); the **breakdown** (CSV, long form; **the earlier periods are the history**); the **retention** table (CSV, long form, counts only: retention beside the headline or as the headline, and the installs by day); the **change log** (CSV; events enter only through this file); the **players** file (CSV `player_id,date,first_seen`: lifecycle).

## 5. Pipeline

1. **Read.** The door numbers the brief's paragraphs and the header's lines as `parsed` facts. Tables stay tables for code; the ledger holds computed aggregates, no rows.
2. **Premise** (the only model call before the draft, stage `mapping`; none without a brief). The model returns quotations of the brief; code accepts a quote only if it occurs verbatim in a paragraph and reads the figure, direction and named event from the quote itself (contract 4.10).
3. **Compute.** Code appends *computed* entries in the order of contract 3.3; a failed check withholds the entries it names.
4. **Gates.** Code decides what may be said: checks, ranges, blockers, the premise, the allowed actions, and for every event the gate line and entries with the fit of every prediction its cause kind allows and of the rival acquisition (contract 9.4).
5. **Draft, verify, report.** The model writes from the ledger and the gate statement only; failed sentences go back with the reason at most twice, then are dropped and listed by code and place, never by text; the final text must hold every printed blocker and notice.

## 6. What code computes

Every result is a *computed* entry (contract 3): one number or one words entry, its location the carrier of metric, window, segment, event and age, written and read by one module. The **basis** says where each stands: published (an original formula), derived (arithmetic on definitions) or judgement (a choice of this design).

| Computation | Basis | Contract |
| --- | --- | --- |
| Windows and the seven data checks (three states); relations (additive headline), candidates (three counts), the chance count, coverage, the gate of each event; premise (quote check, then arithmetic), looks | derived; thresholds: judgement | 4.1, 4.9 to 4.11, 6, 9.4 |
| Usual range: rank of the current like-for-like change among the earlier ones (centred on the median of all `n + 1`, smallest p `1/(n+1)`, refused below 4); onset over the pair of windows: the first day `d` from which every day to the end lies below the same weekday's minimum of the 4 weeks before `d` (its no-change rates are printed: contract 4.3) | rank: published (`(b+1)/(m+1)`); centre, onset and thresholds: judgement | 4.2, 4.3 |
| Additive split (Adtributor's explanatory power, the base window in place of its forecast; crossed cells beside the marginals); ratio split, effects, reversal flag, funnel (exact Shapley, at most 6 steps), no per-segment mix terms | formulas: published (multi-factor forms from OCR text); substitution, engine: derived; floors: judgement | 4.4, 4.5 |
| Retention: cell states, Wilson, Newcombe, Bonferroni for segments, range over earlier cohorts; event contrast on the same weekdays and installs (change, timing, null rates): 4.9; lifecycle: set identities over two transitions, quick ratio | intervals, identities: published; states, levels, weeks: judgement | 4.6 to 4.9 |

"No sampling error in a whole-population count" is a judgement: the usual range is the metric's own history; only retention has a binomial noise statistic.

## 7. Report structure

Eight model-written sections (seven without a brief: no Premise, and the Mapping block says "no brief"), in this order; each item is one sentence with `cites`. Kinds, citable entries and caps (51 sentences in all) are in contract 7.2.

| # | Section | Content |
| --- | --- | --- |
| 1 | Premise | The asker's size, direction, named segment, other metric and cause beside the computed movement; the brief's figures only here, marked as the brief's; the named cause a verbatim quotation, never a finding, and no agreement word beside it. |
| 2 | What moved | The computed change, the windows and the basis. |
| 3 | Outside the usual range? | Where the change lies among the earlier like-for-like changes, the base window, the looks; or "cannot be judged: history too short". |
| 4 | Where | Contribution, crossed cells, rate and mix with the reversal, funnel, retention, installs, lifecycle. |
| 5 | What coincides | Events in closed frames: dated, scope, timing against the onset, "one of N listed events" with the chance count and coverage, and **how much and when the scope's installs fell**. |
| 6 | Reasons | Typed hypotheses only (`<subject> is one hypothesis for <object>`), each with the check that would test it; no `supported` label. |
| 7 | Conclusions | At most 4 sentences, each restating a result of sections 2 to 5 (D1). |
| 8 | Recommendations | Next checks; behind the gate, typed tests and free-text actions; every investigation before any product action. |

**Printed by code** (contract 10): the Mapping block, checks, parameters, tables, the gate line of every event, the fit line of each hypothesis, the support line of a typed test, the notice of a free-text action, **Not shown** (every blocker with its clearing input) and **Not supported**. **Evidence level**, assigned by code and printed with its chance count: 0 = named in the log only; 1 = a computed relation (in the candidate window, scope moved); nothing above 1 exists in version 1; causal wording is refused at every level.

## 8. The six checks, in short

Six checks read every sentence, in this order; each is a module and a list of rule ids, and every rule is a row of contract 8 with a passing and a failing sentence. One pair per check, **verbatim from its row** (which holds the typed fields and cites):

| # | Check (module) | Ids | Passing sentence (row) | Failing sentence (row) |
| --- | --- | --- | --- | --- |
| 1 | ids and cites (`verify_evidence`) | D1 | “Daily active players changed by -7.99% week over week.” (D1) | the same sentence, citing nothing (D1) |
| 2 | figures (`verify_figures`) | D2 to D4 | “Daily active players fell 7.99% from 5,688.7 to 5,234.4.” (D2, direction word) | “Daily active players rose 7.99% from 5,688.7 to 5,234.4.” (D2, direction word) |
| 3 | binding (`verify_binding`) | D5, D9 to D11, D13, D19 | “iOS accounts for -8.59 pp of the -7.99% change.” (D5) | the same sentence with the declared segment Android (D5) |
| 4 | words (`verify_claims`) | the word classes of D6, D8 to D10, D12 to D15, D18, D19 | “iOS holds 107.5% of the net change.” (Quantifier) | “Most of the fall is in iOS.” (Quantifier) |
| 5 | gates (`verify_gates`) | D7, D8, D17, D18 | “The last day of the current window holds data until 2026-11-29 14:00 only, so rerun when 2026-11-29 is complete.” (D7) | “Fewer new iOS players is one hypothesis for the iOS fall of -12.07%.” in the same run (D7) |
| 6 | reasons and actions (`verify_reasons`) | D15, D16 | “A change in the iOS 3.4 tutorial is one hypothesis for the iOS fall of -12.07%.” (D15) | “Revert iOS 3.4 because it caused the fall.” (D16) |

**The product-action gate** (contract 9.4): seven conditions per event, for both forms of product action. Condition 6 reads the fit of *every* prediction the event's cause kind allows; condition 7 asks that **a sentence recommending the reading of every rival stands earlier in the report** (acquisition, unlogged, always; any logged event of another cause kind in the candidate window): no action is offered while a rival's distinguishing prediction is not `does_not_fit`, unless an `investigate` sentence with a `read_source` of its sources stands before it. That is a recommendation to read, not a reading: on the test case the acquisition rival fits (iOS installs fell 49.40%, below the base week on 7 of 7 days, first on 2026-11-23, 4 days after the release), the gate line says so, the action sentence states those installs and line 7 is printed as discharged by a recommendation. On the generator's worlds (contract 9.4; 464 seeds) no world is open before an acquisition investigation under any of the three file sets; the six-week contrast closes condition 6 in 79 of 80 seeds of the case, 37 of 60 when the tutorial does nothing and 0 of 60 when it is harmful: **condition 7 is the protection that does not depend on the data** (section 15).

**The free-text action** (kind `acts`; the owner's choice) is the model's own words in a fixed frame: a first clause, free but for the word lists and the relative and purpose markers, that names the event once; then only the frames and statements of the gate (contract 8.6). It cites the event's `gate` entry (`open` only when conditions 1 to 4 and 6 hold). Code prints the gate line and a notice beside it (the check is a list of words), and no support line.

## 9. Components

| Module | Responsibility |
| --- | --- |
| `header.py` | the run header: closed keys, one question per gap |
| `errors.py`, `vocab.py`, `ledger.py`, `problems.py`, `fence.py`, `repair.py`, `readers/text.py`, `readers/docx.py` | the exception of the door; the units and trusts; the evidence ledger; the problem and question records; the data fence; the repair loop over slice 1's `Proposer`; the text and Word readers |
| `inputs.py` (adapted), `readers/table.py` (`Table` kept, strict rows) | the door: all files checked and read before any model call; CSV to rows |
| `readers/breakdown.py`, `retention.py`, `changelog.py`, `players.py` | rows to typed tables; gaps and duplicates are kept for `rows_complete` |
| `periods.py`, `quality.py` | ISO date and week grammar, windows, weekday composition; the seven checks and their states |
| `rank.py`, `decompose.py` | rank entry, onset over the pair of windows, base-window check, looks; contribution and shares, crossed cells, ratio split, effects, reversal, Shapley engine, funnel (exact fractions) |
| `cohorts.py`, `lifecycle.py`, `events.py` | cell states, Wilson, Newcombe, same-age comparison, retention range, event contrast, installs (change, timing), segment sum; flows of two transitions, identities, quick ratio; relations, candidates, chance count, coverage, installs lag |
| `locations.py`, `computed_table.py` | the location grammar (make and parse, one owner); typed results to `Fact`s in the fixed order, withholding, top segments |
| `hypotheses.py`, `gates.py` | the cause table, the fits, the rivals, the registered lists; checks, ranges, blockers, the premise state, allowed actions, the gate line and the three `gate` entries of every event (`diagnose.py` appends them with `Ledger.extended`) |
| `quotes.py` (adapted), `premise.py` | the premise task: request, schema, quote check, premise entries |
| `figures.py` (adapted), `draft.py` (adapted) | the number matcher; the typed sentence, strict parse, size checks, prompt |
| `verify_evidence.py`, `verify_figures.py`, `verify_binding.py`, `verify_claims.py`, `verify_gates.py`, `verify_reasons.py`, `verify.py` | the six checks and their composition (adapted for 1, 2, 4 and `verify.py`; new for 3, 5, 6) |
| `report.py` (adapted) | Markdown and JSON, the tables printed by code, the final-text check |
| `diagnose.py`, `cli.py` (adapted) | the pipeline (step 1: without the model steps); `analyst-iv-diagnose diagnose` with one flag per input role (contract 2.1), `--current` and `--base`, `--out`, `--no-model`, `--replay`, `--model`, `--force` |

**Layering, no cycle:** readers, `periods`, `quality` → `rank`, `decompose` → `cohorts`, `lifecycle`, `events` → `locations`, `computed_table` → `hypotheses`, `gates` → `draft` and the six checks → `report` → `diagnose`.

The proposer interface (`propose(request)`, with `Request.stage` one of `mapping` and `draft`) is slice 1's, imported; the repair loop (feedback sent as one more content block, the log of attempts) is this package's `repair.py`, and no usage or token count exists. Output files: `diagnosis.md`, `diagnosis.json` (the ledger, gates, closed sets, parameters, attempts, dropped sentences and the questions of a run that needs answers).

## 10. Error handling

- **A file that cannot be read as a table or a text** (the refusals of contract 2): refuse with the file and the reason (exit 2); no partial inputs. **A table that reads but has holes** (a missing period, a duplicate row, an absent cell, funnel steps that are not nested) is not refused: `rows_complete` fails, the entries of every window pair are withheld, and the report says so, gives no behavioural explanation and offers `fix_tracking`.
- **A missing header key**, windows that are not 7 or 1 days, a `base` that is not `current` minus 7 days, a key given in the header and by a flag with two values: stop and ask, one question per gap, listed in `diagnosis.md` (exit 5); nothing is guessed.
- **Any other failed check**: the consequence is in contract 6. **The model call fails or returns an invalid structure** (premise or draft): refuse (exit 4); never fall back to unverified text. **Verification still failing after two repairs**: drop the sentences and list them under Not supported by code and place, never by text (exit 1).
- **The ledger and change-log limits** are in contract 3.6. Exit statuses (this package's own): 0 ok, 1 written with a sentence dropped, 2 an input cannot be used, 3 internal, 4 the model, 5 questions.

## 11. Testing

A test must guard behaviour (repository rule); the third column says what a mutation must do to it.

| Test | Guards | A mutation that must fail it |
| --- | --- | --- |
| **Reference values.** Das Gupta Example 5.1 (crude rates 44.727 and 47.694, composition 1.227, rate 1.740) and Examples 2.1 to 2.3; Adtributor Tables 2 to 4; exact-fraction identities for the splits, Shapley and lifecycle; Wilson and Newcombe literals; `p_min` for n = 4, 9, 12, 19; cell-state vectors; the onset on hand-built series (a date, `none`; a step fall on the base window's first day gives `not_located`, on a mid-base day that day) and its null rates; the chance count of the case's log (11 of 14 days); the installs timing's null rates. | the arithmetic the sentences rest on | change the reference, drop the ½, swap base and current, round early |
| **Location grammar.** Make, parse, make, with `\|`, `=`, quotes and line breaks in names; every family's required keys; an unknown or misplaced key refused. | the one contract between producers and consumers | a renamed key |
| **Readers.** One fixture per input, one malformed fixture per refusal of contract 2 (ragged row, duplicate header, comma decimal, mixed grain, unknown key, `base` not `current` minus 7, a percent-only retention export) **and the hole fixtures** (a missing period, a duplicate or absent cell, a blank `retained`, a changing cohort size): they read and fail `rows_complete`. | refuse what cannot be read, and never guess a table | a guessed table; a hole refused at the door |
| **Verifier rows.** One parametrized test per row of contract 8 with its passing and failing sentence (165 sentences in 58 rows), the problem code asserted; the 9 shape sentences of contract 8.7 with their two asserted gaps; **the each-form test of contract 8.4** (every form of every refusal list, held as data copied from the contract, refused in the context its row names; dropping any of those 17 words from a list fails it); **the table of contract 7.2 cell by cell** (a family inside its cell is accepted, one outside refused); the counted nouns of D2 in digits and spelled; tamper tests on a passing report (a number, a segment, a window, a direction word, a share word, a cite). **The free-text tamper test is the D16 free-text row** (contract 8.6), not a second test; `... the point where the iOS fall starts` is asserted to pass (A1), so the gap is a tested fact. | each rule fires; that no free-text action passes a closed gate or a listed word, and that the gap stays visible | a rule turned off; the gate read dropped; the notice removed |
| **Planted causes** (twelve generators; entries and gate states asserted): a one-segment drop; a mix shift with no rate change; offsetting segments; an aggregation reversal, ratio and retention; a coincident release; two overlapping events; a retention drop from cohort quality, from a period step and from a maturity artefact (**a cohort step and a period step give the same entries and only hypotheses with `predicts` `none` and `break_location_by_age`**); churn against fewer new players; a retention headline. Short history, a `within` series, a tracking gap, a partial last day and non-comparable windows are unit cases. | the tool finds the planted segment, says "within the range" for ordinary variation, and stops where it should | a threshold moved |
| **End to end, offline.** Replays written by hand and labelled so: clean, blockers, retention. The case of contract 1, rebuilt from its generator (seed 44), is the fixture; the assertions of section 12 are added step by step, and the acquisition hypothesis fits at the end. | the pipeline as a whole | a gate opened |
| **The gate on generated tables.** One parametrized test over three seeds (44, 1 and 2; 5 s each) **asserts the order rule, not a reading of the data**: without a retention table ev5's gate line has conditions 2 to 4 holding and condition 7 pending, so a product action with no earlier `read_source` of the acquisition sources is refused and passes after one; the two-week table the same (step 7's reader); on `retention6w`, seed 44, the gate closes at condition 6 (+2.92 pp). The `installs_up` fixture exercises the branch no seed reaches (installs rising, the rival `does_not_fit`). **The scans of contract 9.4** (464 seeds; simulation alone: 7 minutes for the case's 80, 42 for all) **are evidence, not tests**: a dropped condition 7 is caught by one seed, a per-day onset baseline by the mid-base step fall above, the rest by `case_numbers.py`. | that no file set gets a free holdout of the asker's release | condition 7 dropped; a `split_by` sentence accepted |
| **Case files.** `sim.py`, `make_files.py`, `gen_retention.py` and `case_numbers.py` (141, 102, 39 and 181 lines) are committed with this design in `analyst-iv-diagnose/docs/design/case/` and moved to `tests/` in step 1 (reformatted there for slice 1's lint, about 150 findings, so the counts change), and `case_numbers.py` is deleted in step 7 once the real modules reproduce its figures; the example checker, the seed scans and the renderers are throwaway. | the case's inputs and, up to the contrast, its figures have a durable source; the retention headline, lifecycle and looks figures are reference values of steps 6 and 7 | the generator or a rule changed without the figures |
| **Origin headers.** A script (not a test of the package, run in the gate) checks that each name a header lists as kept is a definition with the origin's text. | a header that no longer says what the file keeps | a kept definition edited |
| **Independence and guards.** One scan that `analytics_lab` is named nowhere in the code, tests, README and examples (`docs/` excluded, as in slice 1); the network and environment guard of slice 1's plan tree (`conftest.py`, written whole here) with one test; `schemas.py` on the premise and draft schemas. | the independence rule; no network in a test; the API schema subset | a socket opened |
| **Live run.** Once, on synthetic briefs; the result written in the README (T25). | what offline replays cannot show | |

Causal-word refusal is tested by the word rows, not by a scenario (no model runs offline). Not tested, because nothing would break: a names pin (a rename fails at collection), a Referee install, a list of unrun methods in every report (it lives in the README).

## 12. Build order

Each step ends in a command that works. One plan covers all of it, with a cut line. Lines are estimates (section 13).

| Step | What | Command that works | Assertions on the case |
| --- | --- | --- | --- |
| 0 | Slice 1 on main (nothing to merge); the adapted files name slice 1's plan tree commit. | `pip install -e "../analyst-iv[llm]"` (slice 2 has no package yet) | none |
| 1 | **No model.** Package and CI job; header; the door (adapted), table and breakdown readers; periods; checks `window_shape`, `partial_window`, `rows_complete`, `parts_sum_to_total` (the other three `not_checkable`); additive contribution and shares with the crossed cells; `locations`, `computed_table`; the report core and `cli` (adapted, no model sections); the data-gate and blocker part of `gates`; the code-printed tables (the Mapping block's closed sets arrive in step 4); `diagnose.py` without the model steps; the case files of contract 1 (463 lines, from `docs/design/case/`). About 2,500 lines. | `analyst-iv-diagnose diagnose --no-model --header h.md --breakdown b.csv --out out/` | iOS holds 107.5% of the net change; the crossed splits (iOS in the US -11.54%, in the rest of the world -12.91%); the hole fixtures fail `rows_complete` |
| 2 | Ratio metrics: numerator and denominator effects, two-factor split, entry and exit, reversal, crossed split; then funnel steps by the exact Shapley engine, last. About 450 lines. | the same, on a ratio table and a funnel table | Das Gupta vectors; reversal flag |
| 3 | Usual range: rank, onset, base-window check, looks. The series for change-log scopes are tested with a hand-given scope list (the log arrives in step 5). About 300 lines. | the same, printing the range table | n = 12, `beyond_all`, p_min 0.0769, median 0.49%, onsets 2026-11-23 (iOS) and 2026-11-25 (total); `looks` m 4, k 2; short history; a `within` series; hand-built onsets: a date, `none`, `not_located` (a step on the base window's first day) |
| 4 | **Model layer.** The typed sentence and closed sets; the files adapted from slice 1's plan tree: draft, verifier engine, `figures`, report sections and quotes; the six checks with the shapes and the lemma table; the premise task; typed hypotheses and the fits the entries so far can read; the allowed actions; replay; offline end to end. About 5,000 lines. | `analyst-iv-diagnose diagnose ... --replay r.json` writes `diagnosis.md` and `.json` | the case without log and retention end to end; 66 of the 165 sentences and 1 of the 9 battery rows, those whose entries exist at step 4 |
| 5 | Change log: reader, events and the event frames of D13, relations, candidates, chance count, coverage; the `definition_or_tracking_change` check; event hypotheses; the rival and the gate with its entries; `run_check` and `product_action`. About 1,100 lines. | `--changelog` | `coverage.events_listed` 6, `n_in_L` 2, `n_window_scope` 1, 11 of 14 days; **the ev5 holdout, typed or free text, is refused at condition 7 until a `read_source` of the acquisition sources stands before it** (seeds 44, 1 and 2, no retention table: file set A); the 29 sentences and 5 battery rows that cite an event, relation or gate entry |
| 6 | Lifecycle: players reader, flows, identities, quick ratio, the `players_tie_out` check, the `new_players_move_with_movement` fit. About 420 lines. | `--players p.csv --current 2026-11-29 --base 2026-11-22` with `basis: day_vs_week_earlier` (a day pair; the week-over-week header of the case offers no lifecycle) | the `daypair` flows 601 new, 408 retained, 4,192 resurrected, 5,589 churned; identities; the 5 lifecycle sentences |
| 7 | Retention: reader, cell states, intervals, same-age comparison, marginal split, segment sum, range, contrast on the same weekdays, installs timing, `break_location_by_age`, the headline mode. About 1,000 lines. | `--retention` | mix -2.99 pp, rate +0.91 pp, reversal; iOS installs -49.40%, first below the base week on 2026-11-23, 7 of 7 days; `looks` m 7, k 3; the two-week table: no contrast, file set B (the gate state, the rival's fit `fits`); **`retention6w`: contrast +2.92 pp, the holdout closed at condition 6 (the free-text tamper row of D16)**; file set C; maturity artefact; cohort and period step give the same entries; the 65 sentences and 3 battery rows of retention and installs; `tests/case_numbers.py` deleted |
| 8 | Live run (the owner supplies a key, a spend limit and a stop value as in T25; at most 6 calls of `propose()` per run by construction (the premise and the draft, each one call and at most two repairs; the SDK may retry a call, so this does not bound HTTP requests); the cost is read from the provider console, because slice 1's `Response` carries no token count); README (status, limits, the imported names, the named-not-computed list); the root README row. | the live run | the word classes are loosened or tightened from T25's measured drop rates |

**Cut line: after step 4**, about 8,250 of 10,770 lines (77%): a verified diagnosis for additive and ratio metrics with next checks, and no change log, no lifecycle, no retention and **no product action** (both forms need step 5). Owner answers 3, 4 and 8 stay unbuilt if the plan stops there; the premise (default 2) is the first to move behind the line if it moves. Steps 5 to 7 need nothing of each other in code but edit the same shared files, so they are built one after another.

## 13. Size

By analogy to the modules of slice 1's plan tree (11,598 source lines, 3,138 collected tests, 25,427 test lines, 26 task sections; slice 1 on main is 1,100 source lines and 101 tests); **estimates, not measurements**, except the eight owned modules, which are measured.

| Part | Source lines | Slice 1 analogue (lines) and the pricing |
| --- | --- | --- |
| The eleven adapted files of section 3 (4,290 at the plan tree's size) | 5,500 to 5,900 | the seven other adapted files +320; `verify_claims` 1,380 to 1,580 (engine kept, about 340 of 800 lines, plus 17 word classes at about 55 lines each, the frames and the kind rules); `report` 1,500 to 1,700 (slice 1: 1,193) |
| New compute | 3,000 to 3,400 | periods, quality, rank, decompose, cohorts, lifecycle, events, locations (90 to 490 lines each), `computed_table` 600 (slice 1's: 304 for one set of facts; here 18 families), hypotheses 230, `gates` 510 (slice 1's: 467 for 18 reasons and 22 blockers; here 23 blockers, 7 checks, 7 actions, the gate and its rivals) |
| New readers, header, premise | 660 to 760 | six small modules of 90 to 150 lines |
| New checks 3, 5, 6 | 740 to 890 | binding 320, gates 150, reasons 320 (two forms of product action) |
| Pipeline | 200 to 250 | `diagnose.py` |
| The eight owned modules of section 3 (measured) | 619 | `errors`, `vocab`, `ledger`, `readers/text`, `readers/docx`, `problems`, `fence`, `repair` |
| **Total** | **10,700 to 11,800** (0.92 to 1.02 of the plan tree's slice 1); about 11,390 by step | |

Tests: **2,795 to 3,395 collected cases** (0.89 to 1.08 of the plan tree's 3,138; the owned modules add 45): about 1,400 adapted plus 1,350 to 1,950 new (rule rows, the each-form test with its 487 forms, readers, reference values, compute modules, the three seeds, planted causes). Task sections: **30 to 34** against slice 1's 26 (about 32: 6, 3, 2, 8, 5, 2, 4, 2 for steps 1 to 8). The kept share of each copy was not measured per file. The reduced forms (templates for the fact sections, model sections in three places only, no funnel engine, a thinner retention) are ruled out by owner answers 2, 3, 4 and 7.

Risk, highest first: **the model layer** (verifier and report adapted from slice 1's plan tree, typed sentence, frames, word rows; false-reject rates unmeasured); **retention** (real exports unseen, the headline mode); **the change log** (onset, overlap, the rival, the gate, free text); **lifecycle** (grain, file size); **the live run** (T25). Lowest: the two-factor split and the rank (12 lines).

## 14. Out of scope

SQL (slice 2b, a separate step: the lab's read-only SQL guard is copied then, with a test); **a semantic layer** (named metric and dimension definitions in place of the header's keys: a later addition, the owner's note of 2026-12-02, not designed here); Excel; the dashboard image and its reader; wide-form retention; Word and Markdown tables as data; events in prose; months, quarters, year over year, any base but the same window a week earlier; the one-row-per-player players file and segment columns in it; per-segment funnels; crossed retention exports; per-segment mix terms; lifecycle on a week-over-week mean (summing the seven day pairs); **relations, the contrast (F5), the gate and product actions for a ratio, funnel or retention headline, and any onset on a day pair** (the change log is still printed by date and checked; default 10); a UI; connectors; real or production data; forecasts; a search of all dimensions for the largest contributor. **Named and never computed:** the list of contract 9.6.

## 15. What is not verified

- **No real data exists** for this task; every rate quoted comes from invented generators, so the behaviour of the usual-range check on the owner's metrics is unknown. The printed smallest p is exact only for exchangeable changes (contract 4.2): **not a false-alarm rate**. **The onset** (contract 4.3) needs 42 days, **exists in series with no change** (in 38.7% to 62.1% of the series whose change is beyond all 12 earlier changes, more with a longer history; 38.0% of the generator's no-change seeds) and can precede the event it is read against (a negative lag): a timing aid, never a test. It does separate a release that breaks iOS on its own day (a date in 34 of 40 and 24 of 24 seeds, lag 0 in 29 and 22) from the planted world (lag 4 in 59 of 80 seeds, 1 to 6 in all). **The pointing label is no test either**: F3, F4 and level 1 are written for the innocent release in 80 of 80 planted seeds, the guilty one in 9 of 40 and 5 of 24, and an unrelated one in 6 of 200 seeds with nothing happening, 6 of the 12 whose change is beyond all earlier changes: they say when and how often by chance, never why.
- **The parameters are proposals with no source**, tested on the planted inputs only (contract 5). So are the onset rule, the `24h` cell-day rule, the fit rules and their floors, the registered lists, the premise's name matching, the frames and the time-word rule (judgement); Das Gupta's multi-factor forms were read from OCR text.
- **A person reads the model-written sections; code guarantees the figures, the cites, the bindings and the listed words only.** The word lists and the frames are lists. Contract 8.4 refuses the paraphrase classes the checkers found where a structural rule exists; 8.8 lists 8 classes that still pass, and **two are asserted to pass** (contract 8.7): C14, a refutation of the brief's mechanism, and A1, `Revert iOS 3.4 for iOS players, the point where the iOS fall starts`, **a free-text action whose ground is a causal claim in other words** (a free-text action is verified by the gate, the cites, the event frames and the word lists only: the owner's choice). False-pass and false-reject rates on real drafts are unmeasured; with 17 word classes the repair and drop rate is a bet (slice 1's rehearsal needed a repair in 14 of 26 drafts with fewer) and T25 measures it. **False rejects are expected**: a second unsigned figure after `or` or `and` (`fell by 454.3, or 7.99%`), the from-to form with a period between the figures, a sentence with no figure (`Android moved the other way`) and `than` beside a range entry are refused for no safety reason; the prompt asks for one figure per fact.
- **Slice 1's live call is not proven** (T25: `AnthropicProposer` has not been run, and a repair sent as one more content block of the same turn has not been tried); this package inherits that untried behaviour with a model.
- **The gate protects less than it looks.** Condition 7 does not read the cause: it asks for a sentence recommending the reading of every rival, and the fit of the acquisition rival rests on the size of the change in installs (the day is printed beside it, not read), from the retention table (the players-file route is read only where the gate is closed already). The contrast of condition 6 needs seven cohort days a side, every weekday once, closes on a point estimate (no power claim) and is absent on a two-week table. **A stricter condition 7, closed while the rival fits and not discharged by a sentence, is an option the owner declined (row 12)**: it turns the D16 Passes on the case, where the rival fits in every seed, into Fails and leaves the unlogged rival to the analyst outside the report.
- The shapes of real exports (lag, definitions, crossed dimensions) are unknown, the reader contracts are proposals, and the premise step's recall is unmeasured (its answer is accepted only as verbatim quotes).
- **Multiplicity under dependent looks is not established**: no adjusted decision is made on a rank p; Bonferroni covers only retention segment intervals, whose ages share users; an event's contrast is unadjusted and only closes a gate. Retention intervals are binomial noise only (cohorts varied about twice the binomial spread in the research example); the `24h` rule is conservative by up to a day.
- **Game-domain knowledge** (what "active" means, store featuring, the live-ops calendar, payday) and **metric semantics** (distinct counts across segments, an attribute that migrates read as a mix shift, late data under-counting recent days) enter only through the inputs.
- **Sources.** Subagents opened them; the lead re-checked arithmetic identities, not every source. Section 17 marks the primary sources nobody opened or read in part: their formulas come from opened secondary sources and were checked numerically.
- **Checked while writing this design** (throwaway scripts, not an implementation; the generator and its files are committed, default 11): the nine imports of revision 7 (slice 1's plan tree) loaded with Referee blocked, and in revision 8 `analyst_iv.proposers` does; a copy of `figures` with the diff of section 3 reads `5 checks could not be run` and `Three checks could not be run` as quantities, where slice 1's plan tree's reads neither; the case's numbers were recomputed from the generator's files; every example (165) comes out as its row says within the caps of contract 7.1, with a passing and a failing sentence for every new or changed rule; the 9 battery sentences come out as expected and the each-form test refuses all its forms; the seed scans of contract 9.4 were run, and two independent codings of the onset rule agree. No independent reader has seen revisions 7 and 8.

## 16. Defaults taken

Decided here, with the reason; none needs the owner.

| # | Default | Value | Why |
| --- | --- | --- | --- |
| 1 | Retention as the headline | allowed; relations and product actions: row 10 | owner answer 3 lists retention as a metric kind |
| 2 | The premise machinery | on: one model call, `quotes.py` (about 120 lines), `premise.py` (about 110) | the brief's size and named cause are what the report must stand beside; the first thing to move behind the cut line |
| 3 | Values, floors, caps, windows | contract 5 and 7.2 | proposals tested on the planted inputs; a refused test is the cheaper error |
| 4 | Step statistic with placebo dates | not computed; named in contract 9.6 | about 6 entries per event, three parameters and 15 to 26 weeks of history |
| 5 | Retention interval levels | contract 4.6 and 4.9 | one planned comparison per event; segments are scanned |
| 6 | Gross floor | contract 4.4 and 5 | a small net change gives shares far above 100% in both directions |
| 7 | Lines printed by code | the gate line, the fit line, and for a typed test the support and data-needs lines, written from typed fields | the model writes every section; code prints what it can compute |
| 8 | Time zone, Wilson, lifecycle, players file | contract 2.1, 2.2, 4.6, 4.8 | Referee is not imported; the players file stays at three columns and the door's 20 MB |
| 9 | After the merge | this design and the contract are deleted (the case files already live in `tests/`); the Decisions table moves to the README | plans and specs are scaffolding; git keeps them |
| 10 | Relations, the contrast, the gate and product actions | an additive headline on 7-day windows only; for a ratio, funnel or retention headline, or a day pair, the log is printed by date and checked and `gate.state` says why (contract 4.3, 4.9) | `scope_share` and `scope_moved` are defined on additive cells, per-segment mix terms are not computed (contract 4.4, 4.5), and a day pair has no pair of windows to search for an onset |
| 11 | The case's generator and files | committed with this design in `analyst-iv-diagnose/docs/design/case/` (463 lines), moved to `tests/` in step 1; `case_numbers.py` deleted in step 7 | every number the two files quote depends on that exact generator |

## 17. Sources

"Opened": a grounding reader opened the source and read the passage used; "primary": an original publication or the owner's own documentation of the thing it describes. The research memos are not committed; the vectors are in the tests.

| Source | Used for | Opened | Primary |
| --- | --- | --- | --- |
| Das Gupta 1993 (Census P23-186) | two-factor split, n-factor engine, vectors | yes, OCR text (chapters 1, 2, 5) | yes |
| Kitagawa 1955; Oaxaca and Sierminska 2025 (IZA DP 16188) | the two-component split equals the midpoint split | Kitagawa no (through Oaxaca and Sierminska); the other yes | Kitagawa yes; the other no |
| Shapley 1953 | the value; weights from the definition | no (de Boer and Rodrigues 2020, Shorrocks 1999 draft read) | yes |
| Bhagwan et al., *Adtributor*, NSDI 2014 | explanatory power; Tables 2 to 4 | yes, full text | yes |
| Hernán, Clayton, Keiding 2011; Bickel, Hammel, O'Connell 1975 | aggregation reversal | yes, passages | yes |
| Amplitude lifecycle docs; Hsu (Social Capital) | lifecycle identities, quick ratio | yes | Amplitude yes; Hsu no |
| Hyndman and Athanasopoulos, *Forecasting*, 3rd ed., ch. 5; Phipson and Smyth 2010 | weekday baseline; the (b+1)/(m+1) form | yes, passages | yes |
| Gelman and Loken 2013; Simmons, Nelson, Simonsohn 2011; Barnett, van der Pols, Dobson 2005 | forking paths, looks; regression to the mean | yes; Barnett abstract only | yes |
| Kohavi, Tang, Xu 2020 (chapter 1); Dmitriev et al. 2017; Kohavi et al. 2012 | evidence ladder, metric pitfalls | yes (the book: chapter 1 only) | yes |
| Bernal, Cummins, Gasparrini 2017; Roth et al. 2023; Abadie 2021; Brodersen et al. 2015 | methods named, not computed | yes, passages | yes |
| Brown, Cai, DasGupta 2001; Wilson 1927; Newcombe 1998 | Wilson interval; hybrid score difference | Brown et al. yes; the others no (Newcombe's formula read in `contingencytables`, Zou et al. 2009, `ratesci`) | yes |
| Fosse and Winship 2019; Holford 1983 | age, period, cohort not identified | Fosse and Winship yes; Holford no | yes |
| Documentation of Amplitude, Mixpanel, GA4, AppsFlyer, Adjust, Apple; Google SRE book ch. 12; Akidau et al. 2015 | retention definitions, export shapes, late data | yes, passages | each for its own product |
| Referee `methods.py`; slice 1's design, plan and tree | the Wilson formula and clamping; checks V1 to V9, imports, copies | read | the project's own |
