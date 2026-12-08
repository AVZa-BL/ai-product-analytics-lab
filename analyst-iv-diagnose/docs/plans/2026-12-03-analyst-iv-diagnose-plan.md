# Analyst's IV Diagnose, slice 2: implementation plan

Status: draft for the owner, 2026-12-08 (file dated 2026-12-03, the name agreed before the pause). Builds design revision 7 (`../design/2026-12-02-analyst-iv-diagnose-design.md`, "design N") from its contract (`../design/2026-12-02-analyst-iv-diagnose-contract.md`, "contract N"), build steps 1 to 8 of design 12, and edits neither. Slice 1 (`analyst-iv/`) is not touched by any task.

## Goal

The package `analyst_iv_diagnose` in `analyst-iv-diagnose/`: given a metric that moved between two 7-day windows (or a day and the same weekday a week earlier) and the strict files an analyst prepares (contract 2), it writes `diagnosis.md` and `diagnosis.json`: what moved, whether the move lies outside the metric's own earlier changes, where it sits, which logged changes coincide with it and when, typed hypotheses, conclusions and recommendations. The model writes every section; code recomputes every figure, checks every sentence with six checks (design 8) and prints the tables, flags and limits (contract 10). No causal wording passes; a product action exists only behind the gate of contract 9.4.

## For the owner

**What this plan is.** A task plan: 33 tasks (T00 to T32), one commit each, each with its files, what it builds (by contract section), the tests that guard it, the command that must work at its end and the assertions on the test case. It does **not** hold the code inline, unlike slice 1's plan (44,285 lines). Reason: 11 of the modules are copies of slice 1 files that must be taken from slice 1 **as merged**, and slice 1 is still changing (its local branch `feat/analyst-iv-slice1` took verifier fixes on 2026-12-04). Code written into the plan now would be copied from a moving target. An executor writes each task's code test-first from the contract at the time it runs the task.

**What is decided** (design 2, owner answers of 2026-11-27 to 2026-12-02): files first, SQL later; where it moved, never why; additive, ratio and retention metrics; core plus change log plus lifecycle; separate package using slice 1 as a library; copy what is entangled with experiments; the model writes every section; product actions only behind the gate, typed and free text; one plan with a cut line; strict file contract; lifecycle on a day pair or weekly distinct players; the gate kept as designed. **Out of scope:** the semantic layer (owner's note of 2026-12-02) and everything in design 14.

**The cut line is after step 4 (T19).** Above it: a verified diagnosis for additive and ratio metrics with next checks, about 8,250 of 10,770 source lines (77%). Below it: change log (step 5), lifecycle (step 6), retention (step 7), and the live run (step 8). **No product action exists above the line**; owner answers 3, 4 and 8 stay unbuilt if the work stops there. If anything must move behind the line, the premise (default 2) moves first.

**What you do.** Step 0 is yours: merge slice 1 (T00 to T24 of its plan) and record T25's outcome or state it open. T32, the live run, is yours too: a key, a spend limit and a stop value, as for slice 1's T25. Nothing else needs you; an executor applies T01 to T31.

**Size** (estimates, design 13): 10,100 to 11,200 source lines; 2,750 to 3,350 collected test cases; risk highest in the model layer (step 4), then retention, the change log, lifecycle and the live run.

## Precondition and environment

- **Step 0 gate.** Slice 1's T00 to T24 are on `main`; T25's outcome is recorded or stated open. Until then no task below starts: there is nothing to install (`analyst-iv/` on `main` holds no package).
- **Python 3.12** (`requires-python = ">=3.12,<3.13"`), as slice 1.
- **Install:** `cd analyst-iv-diagnose && uv pip install -e "../analyst-iv[llm]" -e '.[dev]'`. Slice 1 is installed first and not declared as a dependency (Specwright's pattern). Referee is neither installed nor imported; nothing is imported from `analytics_lab` (design 3).
- **Branch:** `git switch -c feat/analyst-iv-diagnose` from `main` after the slice 1 merge; one commit per task; merge with a merge commit (the repository's habit). Commit subjects are given per task; add the trailers your tooling requires.
- **The six steps of every task** (slice 1's convention): 1 write the tests; 2 run them, watch them fail; 3 write the code; 4 run the task's tests and `ruff check`, then the whole suite `python -m pytest -q && ruff check src tests`; 5 record how the tests were checked (a mutation the task names must fail them); 6 commit. T00 and T01 have no red run.
- **Test rule** (`CLAUDE.md`): a test guards a boundary, a reference value, a security property or an output format. One parametrized test over the rows of a contract table, not one test per row. Every task names the mutation that must fail its tests.
- **Copies** (design 3): each copied module's header names the slice 1 file, the slice 1 merge commit, the definitions kept and its one-line diff. The copy-drift test (T12) hashes the kept definitions.

## Index of the tasks

| Task | Step | What | Lines (est.) |
| --- | --- | --- | --- |
| T00 | 0 | Precondition: slice 1 merged; re-take the counts | 0 |
| T01 | 1 | Scaffold, CI job, guards, case files moved to `tests/` | 600 |
| T02 | 1 | Run header and the door (copy), `readers/table.py` | 450 |
| T03 | 1 | Breakdown reader, `periods`, `quality` (four checks) | 400 |
| T04 | 1 | `locations`, `computed_table`; families `parameters` to `movement` | 450 |
| T05 | 1 | Additive split, shares, crossed cells | 300 |
| T06 | 1 | Data gate and blockers, report core and `cli` (copies), `diagnose.py` without the model | 300 |
| T07 | 2 | Ratio split: two-factor form, effects, entry and exit | 180 |
| T08 | 2 | Reversal flag and crossed ratio split | 90 |
| T09 | 2 | Funnel reader and the exact Shapley engine | 180 |
| T10 | 3 | Rank, `range` family, base-window check | 150 |
| T11 | 3 | Onset, `looks`, the range table | 150 |
| T12 | 4 | `figures.py` (copy) and the copy-drift test | 750 |
| T13 | 4 | The typed sentence, closed sets, `draft.py` (copy) | 650 |
| T14 | 4 | Checks 1 and 2 (copies) and `verify.py` | 700 |
| T15 | 4 | Check 4, `verify_claims.py` (copy), and the each-form test | 1,480 |
| T16 | 4 | Checks 3 and 5, new | 470 |
| T17 | 4 | `hypotheses.py`, allowed actions, check 6 (next checks only) | 450 |
| T18 | 4 | `quotes.py` (copy) and the premise task | 230 |
| T19 | 4 | Report sections (copy), replay, offline end to end: **cut line** | 270 |
| T20 | 5 | Change-log reader, `event` family, `definition_or_tracking_change` | 200 |
| T21 | 5 | `events.py`: relations, candidates, chance count, coverage | 300 |
| T22 | 5 | Event frames (D13) and event hypotheses | 200 |
| T23 | 5 | The rivals and the gate (9.4), `gate` entries | 250 |
| T24 | 5 | `run_check` and `product_action`, both forms; the gate test on three seeds | 150 |
| T25 | 6 | Players reader, flows, identities, quick ratio | 300 |
| T26 | 6 | `players_tie_out`, the `new_players_move_with_movement` fit, lifecycle rows | 120 |
| T27 | 7 | Retention reader, cell states, Wilson and Newcombe | 300 |
| T28 | 7 | Same-age comparison, marginal split, segment sum, range, headline mode | 280 |
| T29 | 7 | Installs (change, timing, onset), the event contrast, `break_location_by_age` | 300 |
| T30 | 7 | File sets B and C, `retention6w`, the retention rows; delete `case_numbers.py` | 120 |
| T31 | 8 | README, root README row, decisions table | docs |
| T32 | 8 | **Manual task**: the live run | none |

Lines per step: 1: about 2,500; 2: 450; 3: 300; 4: 5,000; 5: 1,100; 6: 420; 7: 1,000 (design 12). Task sections: 6, 3, 2, 8, 5, 2, 4, 2 (design 13), plus T00.

---

## Task T00 — Precondition: slice 1 merged; re-take the counts

**Gate, no commit.** Check, from the repository root:

```bash
git log --oneline main -- analyst-iv/src | head -1        # slice 1 code is on main
python -c "import analyst_iv, sys; print(analyst_iv.__file__)"  # after the install line above
wc -l analyst-iv/src/analyst_iv/{draft,verify,verify_evidence,verify_figures,figures,verify_claims,report,inputs,mapping,cli}.py analyst-iv/src/analyst_iv/readers/csv.py
```

- Record the slice 1 merge commit; every copy names it.
- Re-take the line counts of the eleven copied files (design 3 counted them on a tree rebuilt from the plan at d9a6907 under Python 3.13). If any copied file grew by more than 20%, re-price T12 to T19 before starting and tell the owner.
- Confirm that the nine imported modules (`vocab`, `errors`, `ledger`, `fence`, `problems`, `proposers`, `repair`, `readers.text`, `readers.docx`) still load without Referee: `python -c "import sys; [sys.modules.__setitem__(m, None) for m in ('referee','numpy','scipy','yaml','anthropic')]; import analyst_iv.vocab, analyst_iv.errors, analyst_iv.ledger, analyst_iv.fence, analyst_iv.problems, analyst_iv.proposers, analyst_iv.repair, analyst_iv.readers.text, analyst_iv.readers.docx"`. If one fails, stop: the reuse path of design 3 needs the owner.

---

# Steps 1 to 4: above the cut line

## Task T01 — Scaffold, CI job, guards, case files moved to `tests/`

- **Files:** `analyst-iv-diagnose/pyproject.toml`, `README.md` (stub), `src/analyst_iv_diagnose/__init__.py`, `tests/conftest.py` (copy of slice 1's network and environment guard), `tests/schemas.py` (copy), `tests/test_independence.py`, `tests/case/{sim,make_files,gen_retention,case_numbers}.py` (moved with `git mv` from `docs/design/case/`, then reformatted for slice 1's lint: about 150 findings), `.github/workflows/ci.yml` (job).
- **Builds:** package, entry point `analyst-iv-diagnose`, ruff config as slice 1. CI job `analyst-iv-diagnose-quality-gate` in `ci.yml` after slice 1's job; path filter output `analyst_iv_diagnose`, filter `^\(analyst-iv-diagnose\|analyst-iv\)/` (so a slice 1 change runs this job: design 3).
- **Tests:** one scan that `analytics_lab` and `referee` are named nowhere in `src`, `tests`, README and examples (`docs/` excluded); the guard test from slice 1 (one); a test that `make_files.py` with seed 44 writes the same files on two runs into temporary folders (no data file is committed, contract 1; the case is the fixture of every later step).
- **Mutation that must fail:** a socket opened in a test; `import analytics_lab` added to a module.
- **Command:** `cd analyst-iv-diagnose && python -m pytest -q && ruff check src tests`.
- **Commit:** `feat(analyst-iv-diagnose): scaffold, CI job, guards and the case generator`

## Task T02 — Run header and the door (copy), `readers/table.py`

- **Files:** `header.py`, `inputs.py` (copy), `readers/__init__.py`, `readers/table.py` (copy of `Table` plus new strict row reading, about 70 lines).
- **Builds:** contract 2.1 and 2.2: closed keys, each once; an unknown key, a repeat or a value outside its set is refused; a missing key becomes one question (exit 5); header from `--header` or the leading lines of a Markdown or text brief; `--current` and `--base` against the header keys (a disagreement is a question). The door: all files checked before any model call; one flag per role; the CSV branch is a table of flag to reader; images and the picture phase dropped (design 3).
- **Tests:** one parametrized refusal test over the malformed fixtures of design 11 that belong to the door (ragged row, duplicate header, comma decimal, unknown key, a key twice, `base` not `current` minus 7, header and flag disagreeing); one test that each missing needed key yields exactly one question.
- **Mutation:** a guessed default for a missing `basis`; a repeated key accepted.
- **Commit:** `feat(analyst-iv-diagnose): the run header and the door`

## Task T03 — Breakdown reader, `periods`, `quality` (four checks)

- **Files:** `readers/breakdown.py`, `periods.py`, `quality.py`.
- **Builds:** contract 2.3 (long form, ISO periods), 4.1 (windows and window values: `sum`, `mean`, `as_given`); ISO date and week grammar, weekday composition. Checks of contract 6: `window_shape` (a mismatch is a question, never a state), `partial_window`, `rows_complete`, `parts_sum_to_total`; `late_arriving_data`, `definition_or_tracking_change` and `players_tie_out` emitted as `not_checkable` with their clearing input. A table with holes reads and fails `rows_complete` (design 10), never refused.
- **Tests:** the hole fixtures (a missing period, a duplicate row, an absent cell) read and fail `rows_complete`; mixed grain refused; `partial_window` states over `as_of` and `data_through` (`passed` only when `data_through` covers the last day).
- **Mutation:** a hole refused at the door; `partial_window` `passed` without `data_through`.
- **Commit:** `feat(analyst-iv-diagnose): breakdown reader, periods and the data checks`

## Task T04 — `locations`, `computed_table`; families `parameters` to `movement`

- **Files:** `locations.py`, `computed_table.py`.
- **Builds:** contract 3.1 (grammar `kind {"|" key "=" json_string}`, keys in the fixed order, one owner), 3.2 (entry, label, classes), 3.3 (emission order, ids stable across steps), 3.5 (withholding), 3.6 (400,000 characters; above it a question). Families `parameters` (every parameter of contract 5 and the lists of 7.4), `window`, `check` (all seven plus `(all)`), `movement`.
- **Tests:** round trip make, parse, make with `|`, `=`, quotes and line breaks in names; every family's required keys; an unknown, misplaced or missing key refused; `movement` of the case: 5,688.7, 5,234.4, -454.3, -7.99%; withholding blanks text, value and unit and keeps the id.
- **Mutation:** a renamed key; two keys swapped in order.
- **Commit:** `feat(analyst-iv-diagnose): location grammar and the computed ledger`

## Task T05 — Additive split, shares, crossed cells

- **Files:** `decompose.py` (additive part).
- **Builds:** contract 4.4: contribution in pp, share of change, base and current shares, rank by `abs(b_i - a_i)`; Adtributor explanatory power with the base window in place of its forecast; crossed cells beside the marginals; `share_floor` and `gross_floor` withholding; `top_segments` and `(other)`; residual against a `(total)` row. Exact fractions, half-up rounding at writing (contract 4).
- **Tests:** reference values: Adtributor Tables 2 to 4; exact-fraction identity (contributions sum to the change); the case: iOS holds 107.5% of the net change, iOS -12.07%, Android +2.08%, crossed iOS in the US -11.54%, in the rest of the world -12.91%; planted causes: a one-segment drop, a mix shift with no rate change, offsetting segments; the `tier` fixture (digit-only segment name).
- **Mutation:** base and current swapped; rounding before summing.
- **Commit:** `feat(analyst-iv-diagnose): additive split with crossed cells`

## Task T06 — Data gate and blockers, report core and `cli` (copies), `diagnose.py` without the model

- **Files:** `gates.py` (data-gate and blocker part), `report.py` (copy: core only, no model sections), `cli.py` (copy), `diagnose.py`.
- **Builds:** blockers of contract 9.5 that step 1 can raise (`check_failed`, `check_not_checkable`, `shares_withheld`, `no_segment_above_floor`, `segments_outside_top`, `time_of_year`); the code-printed tables of contract 10 that exist at step 1 (Mapping block without closed sets, checks, parameters, movement, splits); atomic write of `diagnosis.md` and `diagnosis.json`; exit statuses 0 to 5 (design 10); `--no-model`.
- **Tests:** an output-format test on the case's `diagnosis.json` (keys and entry order); exit 2 for an unreadable file, 5 for a missing key; the hole fixtures produce a report that withholds every window pair and offers `fix_tracking`.
- **Mutation:** a blocker dropped from Not shown; a partial `diagnosis.md` left after a failure.
- **Command that works (end of step 1):** `analyst-iv-diagnose diagnose --no-model --header h.md --breakdown b.csv --out out/`.
- **Commit:** `feat(analyst-iv-diagnose): no-model diagnosis end to end`

## Task T07 — Ratio split: two-factor form, effects, entry and exit

- **Files:** `decompose.py` (ratio part), `readers/breakdown.py` (numerator and denominator columns, contract 2.3).
- **Builds:** contract 4.5: numerator and denominator effects; two-factor rate and mix split (Kitagawa / Das Gupta midpoint form); per-segment rate terms ranked by `abs(rate_term_pp)`; entry and exit of segments present in one window only; no per-segment mix terms.
- **Tests:** Das Gupta Example 5.1 (crude rates 44.727 and 47.694, composition 1.227, rate 1.740) and Examples 2.1 to 2.3; the identity rate effect + mix effect = change, in exact fractions.
- **Mutation:** the ½ dropped from the midpoint weights.
- **Commit:** `feat(analyst-iv-diagnose): ratio split, effects and entry and exit`

## Task T08 — Reversal flag and crossed ratio split

- **Files:** `decompose.py`, `gates.py` (`reversal` blocker and its printed line).
- **Builds:** contract 4.5 reversal (overall rate moves against every segment's rate), crossed ratio split, the reversal line of contract 10.
- **Tests:** planted cause: an aggregation reversal on a ratio (Simpson's form, from Bickel et al. / Hernán et al. structure); the flag `no` when one segment moves with the total.
- **Mutation:** "every" read as "any".
- **Commit:** `feat(analyst-iv-diagnose): reversal flag and crossed ratio split`

## Task T09 — Funnel reader and the exact Shapley engine

- **Files:** `readers/breakdown.py` (funnel form, contract 2.4), `decompose.py` (Shapley).
- **Builds:** contract 4.5 funnel: at most `funnel_steps_max` = 6 steps, exact Shapley over at most 5 step rates (32 evaluations), weights from the definition; steps not nested fail `rows_complete`.
- **Tests:** Shapley efficiency (contributions sum to the end-to-end change) on exact fractions; a hand-computed 3-step example; a 7-step funnel refused.
- **Mutation:** Shapley weights `1/n` in place of the coalition weights.
- **Command that works (end of step 2):** the step 1 command on a ratio table and on a funnel table.
- **Commit:** `feat(analyst-iv-diagnose): funnel steps by exact Shapley`

## Task T10 — Rank, `range` family, base-window check

- **Files:** `rank.py`.
- **Builds:** contract 4.2: rank of the current like-for-like change among the `n` earlier ones, centred on the median of all `n + 1`, `p_min = 1/(n+1)` (form `(b+1)/(m+1)`, Phipson and Smyth), refused below `n_min` = 4; positions `beyond_all`, `within`, `edge`, `cannot_be_judged`; `W0` base-window check and the `base_window_unusual` blocker; `history_short`, `five_percent_unreachable`. Series for change-log scopes are tested with a hand-given scope list (the log arrives in T20).
- **Tests:** `p_min` for n = 4, 9, 12, 19; the case: n = 12, `beyond_all`, `p_min` 0.0769, median 0.49%; fixtures `short`, `tiny`, `within`.
- **Mutation:** median of the earlier changes only; `n_min` off by one.
- **Commit:** `feat(analyst-iv-diagnose): usual range by rank`

## Task T11 — Onset, `looks`, the range table

- **Files:** `rank.py` (onset), `computed_table.py` (`looks`), `report.py` (range table and onset line).
- **Builds:** contract 4.3: the first day `d` from which every day to the end lies below the same weekday's minimum of the `k_weeks` = 4 weeks before `d`; needs 42 days; values a date, `none`, `not_located`; `onset_days`; its no-change rates printed (contract 10). Contract 4.11: `looks` `m`, `k` and their parts.
- **Tests:** the case: onsets 2026-11-23 (iOS) and 2026-11-25 (total); `looks` m 4, k 2; hand-built series: a date, `none`, a step fall on the base window's first day gives `not_located`, on a mid-base day that day.
- **Mutation:** a per-day baseline in place of the same-weekday minimum (caught by the mid-base step).
- **Command that works (end of step 3):** the step 1 command, printing the range table.
- **Commit:** `feat(analyst-iv-diagnose): onset and looks`

## Task T12 — `figures.py` (copy) and the copy-drift test

- **Files:** `figures.py` (copy), `tests/test_figures.py` (adapted from slice 1's, about 1,080 lines), `tests/test_copy_drift.py`.
- **Builds:** design 3 diff: the eight experiment nouns of contract D2 deleted from `_EXEMPT` and `_PARTS` and the `95% interval` alternative; `one` and `two` before one of the 21 counted nouns read as quantities. Copy-drift test: one parametrized test over every copy's kept definitions (named in each header), hashing their source in the installed `analyst_iv`; failure text "slice 1's `<name>` changed: port the change or update the hash".
- **Tests:** the counted nouns of D2 in digits and spelled; `5 checks could not be run` and `Three checks could not be run` read as quantities (slice 1 reads neither); slice 1's kept cases.
- **Mutation:** a byte changed in a kept slice 1 function fails the drift test; a counted noun removed.
- **Commit:** `feat(analyst-iv-diagnose): the number matcher and the copy-drift test`

## Task T13 — The typed sentence, closed sets, `draft.py` (copy)

- **Files:** `draft.py` (copy), `closed_sets.py` (or inside `computed_table.py` if under 80 lines).
- **Builds:** contract 7.1 (the fourteen fields), 7.2 (sections, kinds, citable families, caps: 51 in all), 7.3 (closed sets of a run, printed in the Mapping block), 7.4 (registered lists); strict parse; the prompt; `gates` import retargeted to slice 2's.
- **Tests:** the table of contract 7.2 cell by cell (a family inside its cell accepted, one outside refused); a name outside a closed set is a schema violation; the draft schema passes `schemas.py`; caps per section.
- **Mutation:** one cell of 7.2 widened.
- **Commit:** `feat(analyst-iv-diagnose): the typed sentence and the draft`

## Task T14 — Checks 1 and 2 (copies) and `verify.py`

- **Files:** `verify_evidence.py` (copy), `verify_figures.py` (copy), `verify.py` (copy).
- **Builds:** contract 8.1 (D1 kept; the Conclusions rule: every cited id is cited by a sentence of sections 2 to 5; CUPED twin, V3 and V4 removed) and 8.2 (D2 to D4: period tokens, held names and the age token in place of arm masking; magnitude after a direction word; one unit for an interval; frame figures in their slots; parsed figures only in the premise); `verify.py` composes the six checks in order (checks 3 to 6 stubbed to pass until T15 to T17).
- **Tests:** the rule rows of 8.1 and 8.2 whose entries exist at step 4, one parametrized test with each row's Pass and Fail sentence and the problem code asserted.
- **Mutation:** a rule turned off; `rose` accepted for a fall.
- **Commit:** `feat(analyst-iv-diagnose): checks 1 and 2`

## Task T15 — Check 4, `verify_claims.py` (copy), and the each-form test

- **Files:** `verify_claims.py` (copy), `tests/data/each_form.py` (the forms of contract 8.4, copied as data).
- **Builds:** the engine kept (look-alike letters, windows, `_used`); V5, V7, V9 lists and their `Gates` reads replaced by the 17 word classes of contract 8.4, the loose range phrases and the lemma tables (the event frames come in T22).
- **Tests:** the rule rows of 8.4 that exist at step 4; the each-form test (487 forms: every form of every refusal list refused in the context its row names; dropping any of the 17 words from a list fails it).
- **Mutation:** one word dropped from a list.
- **Commit:** `feat(analyst-iv-diagnose): check 4, the word classes`

## Task T16 — Checks 3 and 5, new

- **Files:** `verify_binding.py`, `verify_gates.py`.
- **Builds:** contract 8.3 (D5, D9 to D11, D13 without events, D19: the declared segment, window, age and metric bind the cited entries) and 8.5 (D7, D8, D17, D18: what a failed or not_checkable check, a short history and the blockers forbid or require).
- **Tests:** the rows of 8.3 and 8.5 that exist at step 4, e.g. "iOS accounts for -8.59 pp of the -7.99% change." passes, the same with the declared segment Android fails (D5); D7 with `partial_failed`.
- **Mutation:** the declared segment not compared.
- **Commit:** `feat(analyst-iv-diagnose): checks 3 and 5`

## Task T17 — `hypotheses.py`, allowed actions, check 6 (next checks only)

- **Files:** `hypotheses.py`, `gates.py` (allowed actions), `verify_reasons.py`.
- **Builds:** contract 9.1 (cause table) and 9.2 (fits) for the predictions the entries of steps 1 to 3 can read (others `cannot_say`); 9.3 actions `provide_data`, `rerun_when_complete`, `fix_tracking`, `monitor`, `investigate`; D15 typed hypotheses `<subject> is one hypothesis for <object>` with their check; D16 limited to refusing any product action (no event exists yet).
- **Tests:** the rows of 8.6 that exist at step 4 (D15 Pass and Fail; "Revert iOS 3.4 because it caused the fall." refused); the fit table over the case's entries.
- **Mutation:** a hypothesis without its check accepted.
- **Commit:** `feat(analyst-iv-diagnose): hypotheses, next checks and check 6`

## Task T18 — `quotes.py` (copy) and the premise task

- **Files:** `quotes.py` (copy of `quote_in`, `_normalise`, `sentences_holding`, `scrubbed`, `object_schema`, `TEXT_SCHEMA`, `MIN_QUOTE_CHARS`), `premise.py`.
- **Builds:** contract 4.10: the one model call before the draft (task `map`); a quote accepted only if verbatim in a numbered paragraph; size, direction, segment, other metric and cause read from the quote; the `premise` family; no brief, no call ("no brief" in the Mapping block).
- **Tests:** a quote not in the brief refused; the case's brief gives `size_agrees` and `cause_text` as contract 3.4; the premise schema passes `schemas.py`.
- **Mutation:** a near-verbatim quote accepted.
- **Commit:** `feat(analyst-iv-diagnose): the premise from verbatim quotes`

## Task T19 — Report sections (copy), replay, offline end to end — **cut line**

- **Files:** `report.py` (the eight sections, Not shown, Not supported, evidence level), `diagnose.py` (model steps: premise, draft, verify, two repairs, drop), `tests/replays/*.json` (written by hand and labelled so).
- **Builds:** design 5 and 7, contract 10; V8's final-text check (the final text holds every printed blocker and notice); dropped sentences listed by code and place, never by text (exit 1).
- **Tests:** end to end offline on the case without log and retention (replays: clean, blockers); tamper tests on a passing report (a number, a segment, a window, a direction word, a share word, a cite: each refused); the 66 of 165 contract 8 sentences and 1 of the 9 battery rows of 8.7 whose entries exist at step 4.
- **Mutation:** a dropped sentence printed by its text; a blocker missing from the final text accepted.
- **Command that works (end of step 4):** `analyst-iv-diagnose diagnose ... --replay r.json` writes `diagnosis.md` and `diagnosis.json`.
- **Commit:** `feat(analyst-iv-diagnose): verified report, replay and offline end to end`

> **Cut line.** Here the package gives a verified diagnosis for additive, ratio and funnel metrics with next checks. It can be merged and used. To stop here: run T31 (README) with the limits of this line and skip T20 to T30; state T32 open.

---

# Steps 5 to 8: below the cut line

Steps 5 to 7 need nothing of each other in code but edit the same shared files (`computed_table`, `gates`, `report`, the verifiers), so they are built in order (design 12).

## Task T20 — Change-log reader, `event` family, `definition_or_tracking_change`

- **Files:** `readers/changelog.py`, `computed_table.py`, `quality.py`.
- **Builds:** contract 2.6, the `event` family (3.4), the event kinds of 7.4, at most 30 events (3.6); the check `definition_or_tracking_change` (contract 6: `failed` when such a row meets the windows; it withholds nothing; else `not_checkable`); blockers `no_change_log`, `log_coverage`.
- **Tests:** a 31-event log refused; the check's three outcomes; events print by date for every metric kind (owner answer 4).
- **Mutation:** the check withholding entries.
- **Commit:** `feat(analyst-iv-diagnose): change-log reader and events`

## Task T21 — `events.py`: relations, candidates, chance count, coverage

- **Files:** `events.py`, `computed_table.py`.
- **Builds:** contract 4.9: `relation` (only for an additive headline at `beyond_all` on 7-day windows, `W1`), `candidates`, the chance count, `coverage` with its fixed caveat sentence; blockers `relations_not_computed`, `onset_not_located`, `overlaps`, `experiment_ramp_overlaps`.
- **Tests:** the case: `coverage.events_listed` 6, `n_in_L` 2, `n_window_scope` 1, 11 of 14 days; the `ratio` fixture has no `relation` or `candidates` entry; planted causes: a coincident release, two overlapping events.
- **Mutation:** relations emitted for a ratio headline; `L` off by one day.
- **Commit:** `feat(analyst-iv-diagnose): relations, candidates and coverage`

## Task T22 — Event frames (D13) and event hypotheses

- **Files:** `verify_claims.py`, `verify_binding.py`, `hypotheses.py`.
- **Builds:** the closed event frames of D13 (dated, scope, timing against the onset, "one of N listed events" with the chance count and coverage); event hypotheses by cause kind (9.1); evidence level 0 or 1 printed with its chance count (design 7).
- **Tests:** the D13 rows; battery rows T1, T3, X1, O3 (contract 8.7).
- **Mutation:** a frame accepting "on the heels of".
- **Commit:** `feat(analyst-iv-diagnose): event frames and event hypotheses`

## Task T23 — The rivals and the gate (9.4), `gate` entries

- **Files:** `gates.py`, `hypotheses.py`.
- **Builds:** contract 9.4 conditions 1 to 4 and 6 per event before the draft; `gate.state`, `gate.rival`, `gate.unread` (3.4), appended last with `Ledger.extended`; the gate line printed by code; the rival `acquisition` in every gate line and each other cause kind in the candidate window; `new_players_not_read` when the rival's prediction is `cannot_say`.
- **Tests:** ev5 on file set A (no retention table): conditions 2 to 4 hold, condition 7 pending, rival `cannot_say`; fixtures `ratio`, `campaign_logged`, `installs_up` (the rival `does_not_fit`, the branch no seed reaches).
- **Mutation:** condition 6 reading only the first prediction.
- **Commit:** `feat(analyst-iv-diagnose): the product-action gate`

## Task T24 — `run_check` and `product_action`, both forms; the gate test on three seeds

- **Files:** `verify_reasons.py`, `verify_gates.py`, `report.py` (support line, data-needs line of 9.6, free-text notice).
- **Builds:** D16 for the typed test and the free-text action (contract 8.6): condition 5 and condition 7 read on the final kept set; an action that fails 7 only is refused with the missing investigation named; the Recommendations print order of 7.2.
- **Tests:** the 29 contract 8 sentences and 5 battery rows that cite an event, relation or gate entry (F1w, FT2 among them); **the gate test**: one parametrized test over seeds 44, 1 and 2, file set A: the ev5 holdout, typed or free text, refused at condition 7 until a `read_source` of the acquisition sources stands before it, accepted after one.
- **Mutation:** condition 7 dropped (caught by one seed); a `split_by` sentence accepted as discharging.
- **Command that works (end of step 5):** the step 4 command with `--changelog`.
- **Commit:** `feat(analyst-iv-diagnose): typed and free-text product actions behind the gate`

## Task T25 — Players reader, flows, identities, quick ratio

- **Files:** `readers/players.py`, `lifecycle.py`, `computed_table.py`.
- **Builds:** contract 2.7 (`player_id,date,first_seen`, about 600,000 rows within the door's 20 MB), 4.8: flows `new`, `retained`, `resurrected`, `churned` over two transitions, set identities, quick ratio (Amplitude, Hsu); `lifecycle_basis` blocker on a week-over-week mean (owner answer 11).
- **Tests:** the `daypair` fixture: 601 new, 408 retained, 4,192 resurrected, 5,589 churned; identities hold exactly; a week-over-week mean gives no lifecycle and says why.
- **Mutation:** resurrected counted as new.
- **Commit:** `feat(analyst-iv-diagnose): player lifecycle`

## Task T26 — `players_tie_out`, the `new_players_move_with_movement` fit, lifecycle rows

- **Files:** `quality.py`, `hypotheses.py`, `verify_*` as needed.
- **Builds:** the check `players_tie_out` (contract 6; failure withholds `lifecycle`); the fit read from `new_change_pct` and `move_floor` (contract 5, 9.2); `identities_failed` blocker.
- **Tests:** the 5 lifecycle sentences of contract 8; planted cause: churn against fewer new players; a tie-out failure withholds the family.
- **Mutation:** `move_floor` compared without the movement's direction.
- **Command that works (end of step 6):** `--players p.csv --current 2026-11-29 --base 2026-11-22` with `basis: day_vs_week_earlier`.
- **Commit:** `feat(analyst-iv-diagnose): players tie-out and the new-players fit`

## Task T27 — Retention reader, cell states, Wilson and Newcombe

- **Files:** `readers/retention.py`, `cohorts.py`.
- **Builds:** contract 2.5 (long form, counts only; a percent-only export refused), 4.6: cell states (`24h` and `calendar` window models, `lag_days`), Wilson intervals, Newcombe hybrid score difference, Bonferroni for segment rows (`1 - 0.05 / m_seg`); `cells_not_observable`.
- **Tests:** Wilson and Newcombe literals (Brown, Cai, DasGupta 2001; Newcombe 1998 as read in `ratesci` / Zou et al. 2009); cell-state vectors; hole fixtures (a blank `retained`, a changing cohort size) fail `rows_complete`.
- **Mutation:** Wald in place of Wilson; the segment level unadjusted.
- **Commit:** `feat(analyst-iv-diagnose): retention reader and intervals`

## Task T28 — Same-age comparison, marginal split, segment sum, range, headline mode

- **Files:** `cohorts.py`, `decompose.py`, `rank.py`, `header.py` (`headline: retention`).
- **Builds:** contract 4.6 and 4.7: same-age comparison, the retention ratio split by `age`, `segment_sum` (`segment_sum_failed`), the range over earlier cohorts (`retention_no_history`), the retention headline (owner answer 3, default 1): `partial_window` read from cell states; no relations or gate for it (default 10).
- **Tests:** the case: mix -2.99 pp, rate +0.91 pp, reversal `yes`; planted causes: an aggregation reversal on retention, a retention headline.
- **Mutation:** cohorts compared at different ages.
- **Commit:** `feat(analyst-iv-diagnose): retention split, range and headline mode`

## Task T29 — Installs (change, timing, onset), the event contrast, `break_location_by_age`

- **Files:** `events.py`, `cohorts.py`, `hypotheses.py`.
- **Builds:** contract 4.9: `installs` (change, `first_day_below_base`, `days_below_base`, `installs_onset`; `above` forms for a rise), the `installs_lag` relation, the event `contrast` on the same weekdays (`contrast_min_days` = 7 a side, whole weeks; `contrast_not_comparable`), and the `break_location_by_age` prediction; the rival acquisition's fit now read.
- **Tests:** the case: iOS installs -49.40%, first below the base week on 2026-11-23, 7 of 7 days; `looks` m 7, k 3; fixtures `weekcohorts`, `installs_small`, `rise`; planted causes: cohort quality, period step, maturity artefact (a cohort step and a period step give the same entries and only hypotheses with `predicts` `none` and `break_location_by_age`); the installs timing's null rates.
- **Mutation:** the contrast on calendar days in place of the same weekdays.
- **Commit:** `feat(analyst-iv-diagnose): installs, the event contrast and break location by age`

## Task T30 — File sets B and C, `retention6w`, the retention rows; delete `case_numbers.py`

- **Files:** `tests/test_gate_seeds.py` (extended), `tests/test_end_to_end.py`, delete `tests/case/case_numbers.py`.
- **Builds:** nothing new in `src`; closes step 7.
- **Tests:** file set B (two-week table): no contrast, the gate state and the rival's fit `fits`; **`retention6w`, seed 44: contrast +2.92 pp, the holdout closed at condition 6** (the free-text tamper row of D16); file set C; the gate test of T24 extended to B; the 65 contract 8 sentences and 3 battery rows of retention and installs (C14 asserted `allowed`); the A1 row asserted `allowed`, so the known gap stays a tested fact (contract 8.7, 8.8). `case_numbers.py` is deleted once the real modules reproduce its figures (design 11).
- **Mutation:** the gate opened on `retention6w`.
- **Command that works (end of step 7):** the step 5 command with `--retention`.
- **Commit:** `test(analyst-iv-diagnose): file sets B and C; the case figures from the real modules`

## Task T31 — README, root README row, decisions table

- **Files:** `analyst-iv-diagnose/README.md`, root `README.md` (one row).
- **Builds:** status, limits (design 15), the imported names, the named-not-computed list (contract 9.6), the Decisions table of design 2 (default 9: it moves here). If the work stopped at the cut line, the README says so and lists what is unbuilt.
- **Tests:** none new (a README test would match prose).
- **Commit:** `docs(analyst-iv-diagnose): README and the root row`

## Manual task T32 — The live run (owner)

- **Owner supplies:** an API key, a spend limit and a stop value, as in slice 1's T25; a ceiling on requests and tokens per run.
- **Run:** once, on the synthetic briefs of the case (file sets A, B, C), `analyst-iv-diagnose diagnose ... --model <default>`; record per run: sentences drafted, repaired, dropped (by rule id), cost.
- **Then:** loosen or tighten the word classes of contract 8.4 from the measured drop rates (one commit, its rows changed with it); write the result in the README.
- **Delete** in the same commit: this plan, the design and the contract (`CLAUDE.md`: plans and specs are scaffolding; git keeps them). If T32 is stated open, delete them after the merge of T31 instead.
- **Commit:** `docs(analyst-iv-diagnose): record the live run; delete the plan and the design`

## What this plan does not verify

- **No task has been run.** The figures quoted come from design revision 7 and its contract, which were checked by throwaway scripts on the generator's files (design 15), not by an implementation.
- **Line and test counts are estimates** (design 13); T00 re-takes the counts of the copies from merged slice 1.
- **The per-task split of the 165 rule sentences** follows design 12 (66, 29, 5, 65); which rows fall in T14 to T17 inside step 4 is the executor's to sort by family.
- **Slice 1 is not proven live** (its T25); the copies inherit its untried behaviour with a model.
- **No real data exists**; parameters are proposals with no source (contract 5).
