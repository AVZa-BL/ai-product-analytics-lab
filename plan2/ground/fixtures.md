# fixtures: the case, its fifteen variants, and the figures the contract states about it

Agent `fixtures`, 2026-12-27. Authority: the committed contract (revision 8) and design; the built tree T00 to T17 as the real code. Paths: `G` = `.../scratchpad/plan2/ground`.

## Files

| File | What it is |
| --- | --- |
| `G/oracle-reuse/build_case.py` | writes the seven case files into a temporary folder (tests/case generators, seed 44), exits if an md5 differs from the pinned sums, builds the real ledger with `diagnose.prepare` (about 20 s, ref venv python) and writes `data/case_ledger.json` |
| `G/oracle-reuse/data/case_ledger.json` | 148 entries in ledger order: `{id, location, label, value, unit, trust, withheld, family}` plus `text`, `file`; the quotes, the roles passed and the CLI flags seen |
| `G/oracle-reuse/data/case_files.md5` | the seven sums, the pinning test, the file sets |
| `G/oracle-reuse/data/fixtures.json` | 16 records: the case and the 15 fixtures of the contract table; ledger recipes in machine form (29 puts, 13 removes; plus one inferred put for `tier`) |
| `G/oracle-reuse/data/data_recipes_run.md` | which data recipes were run on the built code and which were not |
| `G/work-fixtures/` | scratch: regenerated case files, `figures_check.py/.json` (84 figures), `run_recipes.py`, `ledger_probe.py`, `tier_probe.py`, `make_fixtures_json.py`, `recipes/` |

## Method

1. **Fixture list**: read from the table at contract lines 13 to 28 (14 rows). The contract states no number of fixtures. Rows hold 15 names (`installs_up` and `installs_small` share line 26): 6 data (`partial_failed`, `noretention`, `tier`, `daypair`, `retention6w`, `campaign_logged`) and 9 ledger (`short`, `tiny`, `within`, `lean`, `ratio`, `weekcohorts`, `installs_up`, `installs_small`, `rise`). With the case, 16 records. `make_fixtures_json.py` reads the table from the contract file, splits each row into its 4 cells (asserts 4 cells and 15 names) and writes `recipe_text` as written.
2. **Machine form** of the ledger recipes: location strings written with the built `locations.make` (and checked with `parse`); `value` is the text the contract writes; each op carries `precision` (`exact` written by the contract, `inferred` derived by me, `form_only` the contract gives a form without a text), the contract line, and the T17 case entry (id and text) when the location exists in the case ledger built at T17.
3. **Case files**: `tests/case/make_files.py` and `gen_retention.py` of the built tree, run into a temporary folder; md5 equal to `SUMS` of `tests/test_case_files.py`; the single pinning test was also run (`1 passed in 23.90s`). `gen_retention.py` printed `rows 126 case rows compared 42 differences 0` (contract line 22).
4. **Case ledger**: `prepare(DiagnoseRequest(header, brief, breakdown, no_model), quotes)` with premise quotes built by `accept_quotes` from the five quotes of the brief (all in paragraph 2). T17 only: the retention, change-log and players inputs are read by the door but nothing computes from them.
5. **Figures**: `figures_check.py` compares every figure the contract states about the case with a source, never mixing: `ledger` (the T17 ledger), `files` (a standard-library computation from the case files using only the contract's definitions) and `stand-in` (the committed `case_numbers.py` run on the files). Each stated figure was checked to occur on its cited contract line (a script; two wrong line numbers were found and corrected).
6. **Data recipes** run at T17 by `run_recipes.py`; ledger recipes that a data edit can mimic were run by `ledger_probe.py`.

## Counts

- Fixtures: 15 plus the case. Data recipes 6, of which run (at least in part) at T17: 4 (`partial_failed`, `noretention` as baseline, `tier` with my assumption, `daypair` without the players file); not run: 2 (`retention6w`, `campaign_logged`).
- Flags at T17: `--header --breakdown --current --base --no-model --out --force --help`. Missing against contract 2.1: `--brief --retention --changelog --players`.
- Case ledger at T17: 148 entries = 20 parsed (2 brief paragraphs, 18 header lines) + 128 computed. By family: parameters 20, window 10, check 10, movement 4, split 54, range 18, looks 5, premise 7. **8 of the 18 families of 3.4 have entries; 10 have none** (funnel, event, relation, candidates, coverage, lifecycle, retention, installs, contrast, gate): 0 gate entries, `gates.gate_facts()` returns `()`. Contract-derived counts for the absent families that the contract fixes: `coverage` 4 (events_listed, first_date, last_date, caveat), `gate` 18 (state, rival, unread for 6 events); `event` is not fixed by the contract (see open issue 11). Withheld at T17: E82, E115, E118 (shares under `share_floor`).
- Ledger id ranges at T17: parameters E21-E40, window E41-E50, check E51-E60, movement E61-E64, split E65-E118, range E119-E136, looks E137-E141, premise E142-E148.
- Figures checked: 84; **76 agree, 8 differ**. By source: files 40 agree; stand-in 8 agree; ledger 28 agree and 8 differ. All 8 differences are build-stage (the family or the input does not exist at T17); none is a contract error:
  1. `premise.cause_event`: contract `ev5`, T17 `none` (no change log).
  2. `premise.other_metric_agrees`: contract `yes: ...`, T17 `not_computable` (no retention table).
  3. `check (all) n_not_checkable`: contract line 386 says 3 (with the players file); T17 4.
  4. `check (all) n_passed`: inferred 4 of 7 (window_shape, rows_complete, parts_sum_to_total, players_tie_out); T17 3.
  5. to 8. `looks` m and k: case m 7, k 3 (line 268); with log and no retention (`noretention`, section 1 table) m 4, k 2; T17 m 2, k 1 (series total W1, W0 only; the iOS and Android series come with the log, the intervals with the retention table). The arithmetic of 4.11 was checked independently: 4 series + 3 intervals + 0 contrasts = 7; exceeded: total, iOS, total's interval = 3.

## What the figures check confirmed (selection)

Ledger: 5688.7, 5234.4, -7.99 percent, change -454.3 (the contract writes 454.3 only at the `rise` row, line 27); iOS -12.07 / share 107.5 / share_base 71.2 / contribution -0.085859 (-8.59 pp); Android +2.08 / share_base 28.8; US share 62.5 / share_base 51.0 / own -9.79; crossed iOS;US -11.54 and iOS;ROW -12.91; W1 range n 12, p_min 0.0769, five_percent_n 19, median 0.49, `beyond_all`, onset 2026-11-25; W0 0.14, n 11, p_min 0.0833, `within`; size_brief `8%`; Android `scope_share` -7.5 percent (34.1 over -454.3), negative and under `share_floor`, so `scope_moved` no (line 479, F1w).
Files: D1 retention 37.50 to 35.41 (iOS 44.34 to 45.85, Android 26.46 to 26.67), change -2.08 pp, rate +0.91 pp, mix -2.99 pp (rate + mix equals the change, exact fractions), reversal; installs shares 61.7/45.6 and 38.3/54.4; Newcombe total -3.92 to -0.24 pp; installs changes iOS -49.40, all -31.48, Android -2.60 with first days and counts 2026-11-23/7, 2026-11-23/7, 2026-11-24/3; day pair 2026-11-22 to 2026-11-29: new 601, retained 408, resurrected 4,192, churned 5,589, active_before 5,997, previous new 965; players.csv 116,229 rows, 3.5 MB; retention6w 42 days 2026-10-19..2026-11-29, age 1 only; 6 events; generator line counts 141/102/39/181 (line 11).
Stand-in: iOS onset 2026-11-23 and total onset 2026-11-25; iOS range n 12 median +0.58; ev5 lag_start 4, in window; ev5 overlaps ev4 and ev6 (ev6 in scope); n_in_L 2, n_on_onset_day 0, "at least 2 on 11 of 14 days"; contrast ev5 on retention6w 42.65 to 45.57 percent, +2.92 pp [+0.60, +5.23]; iOS installs onset 2026-11-23; the two-week table gives no contrast days for ev4, ev5, ev6.

## What could not be done

- The 10 families absent at T17 cannot be built from the code: no ledger entries for `relation`, `candidates`, `coverage`, `event`, `lifecycle`, `retention`, `installs`, `contrast`, `funnel`, `gate` (the figures above were computed independently from the files or read from the stand-in, labelled so).
- `retention6w` and `campaign_logged` could not run (no flag, no computation); `ratio`, `weekcohorts`, `installs_up`, `installs_small`, `rise` need families that do not exist.
- `tier`: the contract's -3.10 percent (line 383) could not be derived (open issue 9).
- The `looks` figures m 10 / k 5 for `retention6w` (line 268) were checked by arithmetic of the contract text only, not computed (the retention range of the total and the contrast intervals are not computed anywhere).
- No `gate` entry exists, so the gate line printed at 9.4 for ev5 could not be reproduced; only its inputs that the ledger holds (beyond_all, n 12, p_min 0.0769, base window within, share 107.5 against 71.2) were confirmed.

## Open issues (contract line, my reading)

1. **Fixture count** (lines 13-28): no number stated; 15 names in 14 rows (line 26 holds two). Read: 15 fixtures plus the case.
2. **`short`, `tiny`** (lines 15, 16): "the total's" does not name the window. Read: W1 (the headline). W0's total is unchanged.
3. **`short`** (line 15): median, min, max, position, onset unchanged (the D8 Fail at line 433 quotes median 0.49 at n=4). A real 42-day run gives min 0.14 where the case holds -1.95; the recipe keeps -1.95.
4. **`tiny`** (line 16): `onset_days` (case: 5; defined only with a date onset, 3.4 line 137), median/min/max, `looks.k`, and `relation`/`candidates` (4.9: only at `beyond_all`; D8 line 453: below `n_min` "no onset, no relation") are not said; families touched lists `range` only. Read: only the four stated entries change; a stale `onset_days` 5 and the relation entries remain. A real 28-day run builds no `onset` and no `onset_days` entry (not `onset` `none`), median 0.14, min 0.14, max 0.49, `looks.k` 0.
5. **`within`** (line 17): the recipe changes `position` only; 4.3 gives onset entries for `beyond_all`. The real code at `within` builds neither `onset` nor `onset_days` (windows moved back a week: `provide_data`, `monitor`).
6. **`lean`** (line 23): "five checks in all" read as five `not_checkable` (n_passed 2, n_failed 0, n_not_checkable 5; the real T17 run without `(total)` rows gives exactly that). The contract gives no state text for these two checks; the base ledger must be the case with the players file (set B). `gate.unread` of each of the six events gains "parts sum to total" and "players tie-out"; their order is not given (section 6 order puts parts sum between partial window and late-arriving data).
7. **`ratio`** (line 24): the base ledger is not named (read: set C, the six-week table, retention headline); what happens to the `movement`, `split`, `funnel` and `range` entries of a retention headline is outside the recipe; `gate.rival` and `gate.unread` are not mentioned; "every `gate.state`" read as the six events' `gate` entries. The relation and candidates removal is by family (all entries).
8. **`weekcohorts`** (line 25): `installs_onset` exists only with 42 days (3.4 line 143), so on the two-week case the third remove matches nothing; the rule "a remove that matches nothing raises" (plan note 3.3) would fire. `relation.installs_lag` is not mentioned. Read: the three stats are removed from every installs row (all, iOS, Android).
9. **`tier`** (line 20, D2 row line 383): no rule for assigning tier values or how many; "Tier `2` fell 3.10%" has no natural derivation (probe: class index -9.78/-7.33/-5.24, id mod 2 -8.34/-7.62, mod 3 -8.65/-8.37/-6.92, new against old installs -19.4/+21.2). The one-value run gives -7.99 percent. A hand-made assignment with a balancing cell can give any figure; that is what the earlier attempt did. Read: for the D2 row only the digit-only name matters (a figure written as `Tier 2` or `tier 2` against the entry's text 3.10), so a ledger override of the split entries of a segment `tier=2` (own_change_pct -3.10) would serve; the contract gives no values for its other entries.
10. **`installs_up`, `installs_small`, `rise`** (lines 26, 27): `installs.base` and `installs.current` are not changed by the recipes; whether the segment rows carry `dim="platform"` in the location (grammar: `dim` optional) is not said (T17 split entries carry it); text of a positive pct2 read as `15.00` (no plus; case texts like `0.49`). `rise`: "the `below` entries" read as iOS's; the family rule (line 143) gives every row above entries for a rising headline; `movement.base`/`current`, split, range and relation entries of a rising headline are not mentioned.
11. **`event` family** (line 137): "`start`, `end`, `rollout_share` (words; only those the log gives)": whether `end` is written when the log leaves it empty is not clear (case: 5 of 6 events have no end), so the count of `event` entries is 12 or 13 or 18.
12. **`daypair`** (line 21): the base file set is not named (read: set A plus the players file, as the built tests' `day_pair`), the header form (current/base as flags or keys) is open; the real run without `--players` shows window dates `base 2026-11-22; current 2026-11-29 (a day against the same weekday a week earlier)` and no onset entries.
13. **`partial_failed`** (line 18): the contract's withheld list lacks `funnel` and `lifecycle`; the built tuple holds `funnel` too and withholds `lifecycle` for W1 (not observable on the case). Premise entries that restate the movement are withheld too (built `_RESTATES`).
14. **`-454.3`**: the contract never writes the case's change value; line 27 writes 454.3 for `rise`. Read as the sign turned.

## Not checked

- Any value of an entry of a family absent at T17 as an entry text (the formatted text and ledger order of `relation`, `candidates`, `coverage`, `installs`, `retention`, `lifecycle`, `contrast`, `gate`); only the numbers behind them.
- That the contract's 165 example sentences agree with the rules (not this task).
- Mutation or coverage evidence for the recipes (they are data for tests, not code).
- The old oracle (lost): none of its values was used.
- One `git status` was run once by mistake in the ref tree (read-only, output empty); nothing else touched git, and no file outside `G/` was written (the single pinning test ran with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`).
- Another agent edited `ref/analyst-iv-diagnose/src/analyst_iv_diagnose/repair.py` at 11:45 (its `.pyc` at 11:45:58 is not mine; my runs used `-B`). My recipe runs came after that edit; the case ledger was rebuilt afterwards with `build_case.py` and is byte-identical to the one built before (`cmp`), so the ledger code was unaffected.
