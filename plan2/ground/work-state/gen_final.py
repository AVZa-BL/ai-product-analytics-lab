"""Compose G/state.md: headline findings first (at most 120 lines), then the evidence.
Generated tables come from stub_vs_built.json, t18-seam.json, check_imports outputs; the prose is typed here."""
import json
from pathlib import Path

P = Path('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2')
G = P / 'ground'
W = G / 'work-state'

seam = json.load(open(G / 't18-seam.json'))
svb = json.load(open(W / 'stub_vs_built.json'))
strict = (W / 'check_imports.strict.txt').read_text()
withph = (W / 'check_imports.withph.txt').read_text()
extra = (W / 'check_imports.extra.txt').read_text()
verd = {}
for r in seam:
    verd[r['verdict']] = verd.get(r['verdict'], 0) + 1

HEAD = f"""# state: the built tree (T00 to T17) and the seam to T18 to T38

Job `state`, 2026-12-27. Every fact is read from committed text (CONTRACT.md by line, RULES.md, final.json) or comes from a
command whose output is under Evidence. P = `.../scratchpad/plan2`, G = P/ground. Nothing outside G was written; no git was run.

## Files (all under G)
- `t17-state.md`, `t17-api.json`: the map of `ref/analyst-iv-diagnose` (31 modules, 7,425 source lines; 9 test-support files, 1,018 lines;
  `pytest --collect-only -q`: 1,188 tests in 33 files). Per module: lines, docstring line, own / analyst_iv / other imports, public names
  with signatures, dataclass fields, constants with values and line numbers.
- `t18-seam.md`, `t18-seam.json`: the seam table, {len(seam)} rows (task, needed name, source, built file:line, verdict, writer action).
  Verdicts: ok {verd.get('ok', 0)}, differs {verd.get('differs', 0)}, missing {verd.get('missing', 0)}. This file prints the 46 rows that are not ok.
- `state.md` (this file), `state.summary.json`. Scratch, scripts and raw outputs: `work-state/`.

## Headline findings

### A. The built tree
1. T00 to T17 hold 31 modules: 23 of the 37 contract stubs, plus the 8 own modules of RULES (a2). 14 stubs are not built: cohorts, events,
   figures, lifecycle, readers/changelog, readers/players, readers/retention, verify, verify_binding, verify_claims, verify_evidence,
   verify_figures, verify_gates, verify_reasons (T18 to T33 create them).
2. RUN `check_imports.py` on the built tree: 8 imports, 0 problems; src uses 6 of the 9 allowed names, tests add `ReplayProposer`;
   `AnthropicProposer` and `DEFAULT_MODEL` are first imported by T25. `cli.py` has no `--brief`, `--replay`,
   `--model`, `--changelog`, `--players`, `--retention`; `run_diagnosis` does not call the model; `compute_gates` is called with `events=()`.
3. The built test tree holds conftest, blanks, schemas, word, case_data and `case/` only: no `recipes.py`, `rules_harness.py`, `data/`
   or `replays/` (T18 and T25 create them; `recipes.py` 308 lines and `data/rules/evidence.json` 98 lines exist only in `P/sandbox`).

### B. What a writer of T18 to T38 must not take from a stub, a note or the heavy tree (built wins; file:line)
4. `MAX_CITES` is defined in `parameters.py:257` (= 16); `draft.py:45` imports it. Heavy rows with 12 and 13 cites become 16 and 17.
5. `Sentence` (draft.py:185) has 14 fields. Heavy `from_image`, `label`, `test`, `claim` and the section `observations` are gone.
6. `gates.TABLE_NOT_SHOWN` (gates.py:128) is `Mapping[BlockerCode, tuple[text, clearing]]`; heavy `verify_claims.py:615` prints it as a sentence.
   `REASONS`, `shown_codes`, `table_not_shown`, `Gates.verdict/causal_*/ship_*`, `GateVerdict`, `CAUSAL_BLOCKERS`, `SHIP_BLOCKERS` do not exist (T20).
7. Signatures: the stub wins over the heavy file. Heavy `check_figures(report, ledger, arms)`, `check_claims(report, ledger, gates)`,
   `verify(..., arms)`, `run_draft(..., arms=...)` become `check_figures(.., closed)`, `check_claims(.., closed, gates)`,
   `verify(report, ledger, gates, closed)`, `run_draft(ledger, gates, closed, proposer, *, max_repairs, on_attempt)`.
8. T25: `draft.build_request(ledger, gates, closed)` takes 3 arguments (draft.py:566); RULES (e) T25 writes two. `parse_report(text, closed)`
   (draft.py:443) needs the lambda of CONTRACT.md:531. `Request` (main proposers.py:25) has no `max_repairs` (contract line 531 reads one).
9. `diagnose.prepare(request, premise=None)` (diagnose.py:97): the T18 note calls the parameter `quotes`. `DiagnoseRequest` (diagnose.py:63)
   has five keyword-only fields and no defaults.
10. RUN: `build_parser()` has only `--help --version` at the top; every role flag sits on the `diagnose` subparser (7 options today).
    The T18 flag lookup must descend into it and must not hard-code roles that a later task adds.
11. `figures.is_blank` does not exist until T19; `tables._is_blank` (tables.py:174) is private. T24 replaces it.
12. `tables.py` has 13 of the 25 stub names (and 3 the stub lacks: MARGINAL, RANGE_NOTE, ONSET_SENTENCE). Missing: `reversal_lines` (no task; obsolete), `events_table` (T27), `gate_line`,
    `named_cause_row`, `free_text_notice` (T28), `fit_line`, `support_line`, `not_supported` (T24), `data_needs_line` (T29), `lifecycle_table`
    (T32), `retention_tables`, `installs_table` (T34). `looks_line` returns `list[str]` (stub: `str`). `escape_prose` is `tables.py:197`
    (heavy `report.escape_prose`; heavy `test_report.py` imports it from report).
13. `gates.ACTION_RULES` (gates.py:49) is prose (`Mapping[Action, str]`), not predicates; T23 must encode the conditions
    (`allowed_actions`, gates.py:325, has them). `gates.CONDITION_TEXTS` is missing; `Condition`, `EventGate`, `gate_facts` exist (T28 note says it adds them).
14. Loose late types (CONTRACT.md 10.2, lines 1002-1027; all 16 rows checked): `Computed.events/relations/candidates/coverage/lifecycle/
    retention/installs/contrasts`, `compute_gates(events)`, `run_checks(retention/changelog/players)`, `Diagnosis.closed/kept/dropped`,
    `mapping_block(closed)`, `hypotheses.cause_kind_of/admits_instrumentation(event: _Event)`. T24, T27, T28, T32, T34 put the stub types in.
    Built extras to keep: `Computed.denominators`, `Diagnosis.notes`, `rank.series_range(denominators=)`, `decompose.Analysis.denominators`.
15. Stub imports: of 170 own-module imports in the 37 stubs, 152 name something that exists in the built tree; the other 18 are the late
    imports of the 6 unbuilt modules (readers.changelog.Event, readers.retention.{{Cell, RetentionTable}}, readers.players.Players,
    cohorts.{{ContrastResult, InstallsResult, RetentionCell}}, events.{{Candidates, Coverage, Relation}}, lifecycle.Transition). None is missing.

### C. Stubs of built modules that differ from them (13 of 23; the built module wins, CONTRACT.md:1147-1148)
16. computed_table, decompose, diagnose, draft, gates, hypotheses, inputs, premise, quality, quotes, rank, report, tables: 55 differences
    (21 only in built, 16 missing in built, 7 constants, 7 signatures, 3 field lists, 1 method). The table is under Evidence 2.

### D. The heavy tree (read only): what T18 to T38 derive from
17. Whole-file derivations: `verify_evidence.py` 181 (T18), `figures.py` 694 and `verify_figures.py` 347 (T19), `verify_claims.py` 800 (T20; re-quoted
    whole by T21, T30, T32, T36), `verify.py` 87 (T25); tests 513, 1,080, 1,079, 1,850, 608 lines. Sources of adapted parts only: `report.py` 1,193 (T24),
    `cli.py` 172 (T25), `test_report.py` 2,445, `test_cli.py` 498.
18. `repoint.py --siblings` on a copy, then `check_imports.py`: with the built modules as siblings 22 imports / 50 problems are left; 40 of
    the 50 are modules or names that T18 to T25 create (figures, verify_*); the other 10 are heavy-only names (the same 10 as below). With placeholders for every
    stub module, 8 imports / 10 problems are left, all in tests: `computed.{{computed_facts, computed_counts_facts}}`, `referee_bridge.{{RefereeRun,
    CountsArm, run_counts}}`, `readers.csv.read_csv`, `proposers.{{Feedback, ProposerResponse}}`. The extra files add `readout.run_readout`,
    `referee_bridge.*`, `staging.*`, `computed.P_FLOOR`. `repoint` does not split `from analyst_iv import __version__, cli, report` (heavy test_cli.py:24).

### E. Open issues and where the text disagrees with itself (line numbers; my reading is in `open_issues` of the summary)
19. `support_line`, `data_needs_line`, `fit_line`, `not_supported`: CONTRACT.md:1025 and :1035 give T24 three of them; the T24 note says two
    things; the T29 note adds `support_line` and `data_needs_line`. 20. `reversal_lines` and `looks_line` (above). 21. T28/T35 notes cite the
    design's numbers (9.1, 9.4, 9.5, 4.9); CONTRACT.md has the gates in 7.1 (:660), 7.5 (:722), 7.6 (:767). 22. CONTRACT.md:458, :515, :576-590,
    11.2 row 5 :1069 (`task=`, `map`, `calls`, `origin`) are overridden by section 14 (:1143); a writer must read section 14 first.
    23. `KIND_RULES`: stub (typed fields a kind may fill) differs from the T22 note (what a kind must cite).
"""

# ------------------------------------------------------------------ evidence
out = [HEAD.rstrip('\n')]
head_lines = len(HEAD.rstrip('\n').split('\n'))
out.append('')
out.append('---')
out.append('')
out.append('# Evidence')
out.append('')
out.append('## 1. Commands run and what they printed')
out.append('')
out.append('Environment for every run: `PYTEST_ADDOPTS=\'-p no:cacheprovider\' RUFF_NO_CACHE=true`; Python `G/ref/.venv/bin/python`; no git, no network.')
out.append('')
out.append('| command (from `G/ref/analyst-iv-diagnose`) | result |')
out.append('|---|---|')
out.append('| `python -m pytest --collect-only -q` | 1,188 tests in 33 files, 0.72 s (per-file counts in `t17-state.md`, "Test inventory"; they equal RULES 0.2) |')
out.append('| `python work-state/gen_state.py` (uses astmap.py) over src and tests | 31 modules, 7,425 lines; 9 test-support files, 1,018 lines (`t17-api.json` keys `modules`, `tests_support`) |')
out.append('| `python work-state/stubcheck.py` (every `from analyst_iv_diagnose...` and `analyst_iv.<own>` import of the 37 stubs) | 170 imports, 152 ok, 18 names of unbuilt modules; none missing |')
out.append('| `python work-state/diff_stubs.py` (public names and signatures, stub against built) | 23 stubs built, 14 not; 13 of the 23 differ, 55 differences |')
out.append('| `build_parser()` option strings, run in the built tree | top level: `--help --version -h`; subcommand `diagnose`: `--base --breakdown --current --force --header --help --no-model --out -h` |')
out.append('| `len(gates.BLOCKER_CODES)`, `quality.CHECK_NAMES` | 23 codes (include `identities_failed`, `lifecycle_basis`, `contrast_not_comparable`, `new_players_not_read`); 7 names (include `players_tie_out`) |')
out.append('| `python $P/tools/check_imports.py . $P/ground/ref/analyst-iv/src/analyst_iv` (built tree) | 8 imports, 0 problems (`work-state/check_imports.built.txt`) |')
out.append('| `[MAX_SENTENCES[s] for s in draft.SECTIONS]`, `N_MIN`, `P_MIN_ACT`, `P_REFERENCE` | `[5, 4, 4, 16, 6, 6, 4, 6]`, 4, 1/10, 1/20 |')
out.append('| `grep -rn case_numbers src tests` | one hit, `tests/case/case_numbers.py:5`, its own docstring; no import (T36 note holds) |')
out.append('| `repoint.py --siblings` then `check_imports.py heavy <main src>`, three scratch trees under `work-state/repoint/` | section 4 below |')
out.append('')

# 2. stub vs built
out.append('## 2. Stubs of built modules against the built module (`work-state/stub_vs_built.json`)')
out.append('')
out.append('Stub = `P/contract/src/analyst_iv_diagnose/<file>`, built = `G/ref/analyst-iv-diagnose/src/analyst_iv_diagnose/<file>`. The last column is the line in the built file, or in the stub when the name is missing in built.')
out.append('')
out.append('| module | name | difference | line |')
out.append('|---|---|---|---|')
for mod, v in svb.items():
    for dd in v.get('diffs', []):
        name, kind, detail, line = dd[0], dd[1], dd[2], dd[3]
        detail = str(detail).replace('|', '/')
        if len(detail) > 330:
            detail = detail[:330] + ' ...'
        out.append(f'| {mod} | {name} | {kind}: {detail} | {line} |')
out.append('')
out.append('Modules with no difference (the stub is the built file): ' + ', '.join(m for m, v in svb.items() if v['status'] == 'built' and not v.get('diffs')) + '.')
out.append('Not built: ' + ', '.join(m for m, v in svb.items() if v['status'] != 'built') + '.')
out.append('')

# 3. seam rows not ok
out.append('## 3. Seam rows that are not ok (all rows: `t18-seam.md`)')
out.append('')
out.append('| task | needed name | source | built reality | verdict | writer action |')
out.append('|---|---|---|---|---|---|')
for r in seam:
    if r['verdict'] != 'ok':
        out.append('| ' + ' | '.join(str(r[k]).replace('|', '/').replace('\n', ' ') for k in ('task', 'needed', 'source', 'built', 'verdict', 'action')) + ' |')
out.append('')

# 4. heavy
out.append('## 4. The heavy tree, read only (`P/base/analyst-iv/src/analyst_iv`)')
out.append('')
out.append('| task | heavy file (lines) | tests that travel (lines) | imports left after repoint --siblings (built siblings only) | of which heavy-only (no slice 2 module will have them) |')
out.append('|---|---|---|---|---|')
out.append('| T18 | verify_evidence.py (181) | test_verify_evidence.py (513) | `verify_evidence.check_evidence` (its own module); `computed.computed_facts` (test) | `computed.computed_facts`; also the helpers `tests.clean_export`, `tests.referee_runs` (not modules of analyst_iv) |')
out.append('| T19 | figures.py (694), verify_figures.py (347) | test_figures.py (1,080), test_verify_figures.py (1,079) | `figures.{Figure, Stamp, agrees, entry_figures, readings, scan, scan_dates, scanned_text, spelled_quantities, NumberFormatError, is_blank, read_figure, unescaped}`, `verify_figures.check_figures` | `computed.{computed_facts, computed_counts_facts}`, `referee_bridge.{CountsArm, run_counts}` |')
out.append('| T20 (T21, T30, T32, T36 re-quote) | verify_claims.py (800) | test_verify_claims.py (1,850) | `figures.{is_blank, readings, unescaped}`; `verify_claims.{check_claims, CAUSAL_WORDS, SHIP_WORDS, ship_wording, wording_faults}`; resolved but missing in own gates: `REASONS`, `shown_codes`, `table_not_shown`, `GateVerdict`, `CAUSAL_BLOCKERS`, `SHIP_BLOCKERS` | the last three word names and the gates names |')
out.append('| T25 | verify.py (87) | test_verify.py (608) | `verify_claims.check_claims`, `verify_evidence.check_evidence`, `verify_figures.check_figures`; test: `verify_figures`, `verify.{DraftOutcome, run_draft, verify}` | `computed.computed_facts`, `readers.csv.read_csv`, `referee_bridge.RefereeRun`, `proposers.{Feedback, ProposerResponse}`, `report.Readout`, `tests.test_draft.renamed` |')
out.append('| T24 (adapts parts) | report.py (1,193) | test_report.py (2,445) | `figures.{Figure, agrees, entry_figures, is_blank, scan, scanned_text}` | `computed.P_FLOOR`, `referee_bridge.{SRM_ALPHA, CountsRun, RateView, RefereeRun, CountsArm, FindingView, run_counts}`, `staging.{DataMap, TableSource}`, `proposers.ProposerResponse`; and names that are in slice 2 modules but absent: `gates.{ALLOW_LIST, ALPHA_CEILING, REASONS, p_value_name, shown_codes, table_not_shown, CAVEATS, no_verdict_gates}`, `ledger.{place, sentences}`, `problems.Registered`, `report.{Readout, CAVEAT_TEXT, ENTRY_TEXT_CHARS, NO_RECOMMENDATION, PLAYER_LEVEL_CHECKS, REFEREE_LIMITS}` |')
out.append('| T25 (adapts parts) | cli.py (172) | test_cli.py (498) | none left except `readout.run_readout`, `referee_bridge.RefereeRefusal`; test: `from analyst_iv import __version__, cli, report` is not rewritten (mixed names) | `readout.run_readout`, `referee_bridge.RefereeRefusal` |')
out.append('')
out.append('Method: the files were copied to `work-state/repoint/{strict,withph,extra}/analyst-iv-diagnose/heavy/{src,tests}`, `python repoint.py --siblings heavy/src/*.py heavy/tests/*.py` was run from the tree root, then `python check_imports.py heavy <P/ground/ref/analyst-iv/src/analyst_iv>`. "strict": the siblings are the built modules. "withph": empty placeholder modules for every unbuilt stub module are siblings too. "extra": report, cli and their tests, built siblings only. `P/base` was never written.')
out.append('')
out.append('### 4.1 `check_imports.py`, strict (built siblings only), verbatim')
out.append('')
out.append('```')
out.append(strict.rstrip('\n'))
out.append('```')
out.append('')
out.append('### 4.2 with placeholder modules for the 14 unbuilt stubs, verbatim')
out.append('')
out.append('```')
out.append(withph.rstrip('\n'))
out.append('```')
out.append('')
out.append('### 4.3 report.py, cli.py and their tests (built siblings only), problems only')
out.append('')
out.append('```')
out.append('\n'.join(l for l in extra.rstrip('\n').split('\n') if l.startswith(('  ', '14 imports', '27 problems')) or 'problems' in l))
out.append('```')
out.append('')
out.append('Names that the repointed heavy files import from slice 2 modules that exist, checked against the built tree (`work-state/namecheck.heavy.txt`, 140 lines): MISSING are `gates.{REASONS, shown_codes, table_not_shown, CAUSAL_BLOCKERS, SHIP_BLOCKERS, GateVerdict}`, `report.Readout` and `analyst_iv_diagnose.verify_figures` (module). MODULE NOT BUILT are `figures.*`, `verify_*.*`, `verify.*`, and the test helpers `tests.clean_export`, `tests.referee_runs`.')
out.append('')

# 5. open issues
out.append('## 5. Where the text disagrees with itself or with the build (also in the summary)')
out.append('')
issues = [
    ('support_line, data_needs_line, fit_line, not_supported', 'CONTRACT.md:1025 (row `tables` / T24: late column `fit_line(sentence)`, `support_line(sentence)`, `not_supported(dropped)`) and :1035 (item 3: the adder writes them in stub position). The T24 writer note says "support_line and data_needs_line stubs are NOT added now" and also "Write the functions fit_line, support_line, not_supported". The T29 note says it adds `support_line(sentence)` and `data_needs_line(check)`. The stub signatures are `fit_line(ledger, gates, sentence)` and `support_line(sentence, *, fall)`, not the one-argument forms in the table of :1025.', 'T24 writes fit_line, support_line and not_supported (contract wins); T29 writes data_needs_line and, if T24 left support_line as a stub-shaped function, fills it. The stub signatures win over the table.'),
    ('tables.reversal_lines', 'stub tables.py:64; no task note and no contract line names it; built `split_tables` prints `REVERSAL_READING` (tables.py:492).', 'obsolete stub name; nobody writes it.'),
    ('looks_line', 'stub `-> str`, built `-> list[str]` (tables.py:575).', 'built wins (CONTRACT.md:1147-1148).'),
    ('section numbers in notes', 'T28 and T35 notes cite "9.1", "9.4", "9.5" and "notes G.3"; the grounding notes were lost. CONTRACT.md has the seven conditions in 7.1 (:660), the gate line in 7.5 (:722), blockers in 7.6 (:767); :824 and :846 still say "(contract 9.4)" in their own comments.', 'take every gate text from CONTRACT.md 7.x and 8; treat note citations as the design numbering.'),
    ('T28 "adds Condition, EventGate, gate_facts"', 'T28 note; built gates.py has `Condition` :255, `EventGate` :264, `gate_facts` :320 (returns ()) since T07.', 'T28 adds CONDITION_TEXTS and fills gate_facts and compute_gates; it does not add the classes.'),
    ('KIND_RULES', 'stub verify_binding.py: typed fields each kind may fill; T22 note: "what each of the five claim kinds must cite (contract 8.3)".', 'keep the stub mapping; put the cite rules under another name; say so in the section.'),
    ('ACTION_RULES', 'T23 note: "an allowed-when column read from gates.ACTION_RULES"; built value is prose (gates.py:49).', 'encode the conditions in code and test them against `allowed_actions`.'),
    ('max_repairs and Request', 'CONTRACT.md:531 `max_repairs=request.max_repairs`; main `Request` has stage, system, content, schema only (proposers.py:25-29). Section 14.3 (:1160-1166) does not mention it.', 'max_repairs is a keyword of `run_draft` and `DiagnoseRequest.max_repairs`.'),
    ('build_request arity and parse', 'RULES (e) T25 writes `build_request(ledger, gates)` and `parse=parse_report`; stub draft.py:195, built draft.py:566 and CONTRACT.md:515, :531 use `(ledger, gates, closed)` and the lambda.', 'contract and built win.'),
    ('replay and task names', 'CONTRACT.md:117, :125, :458, :511, :515, :576-590 and 11.2 row 5 (:1069) say `task=`, `map`, `calls`, `origin`; section 14.3 and 14.4 (:1160-1171) say `stage=`, `mapping`, `{"mapping": [...], "draft": [...]}`.', 'section 14 wins (it says so, :1143); writers of T25 and T36 read it before section 5.'),
    ('T24 and the heavy report.py', 'needs.md section 1 says T24 "re-quotes report.py (1,193) whole"; final.json T24 has source_files [] and modifies_existing report.py, tables.py, test_report.py; built report.py (425 lines, Origin header) was written by T09.', 'T24 edits the built report.py; the heavy file is a source for the final-text check and `missing_blockers` only.'),
    ('vocab.UNITS', 'built `vocab.Unit` has 6 values (percent, fraction, pp, money, percentile, basis_points); `UNITS` lists 4 (vocab.py:22-24).', 'not a seam; T19 `figures` reads `Unit`. Left as built; not checked against the contract.'),
]
out.append('| item | the lines that disagree | my reading |')
out.append('|---|---|---|')
for a, b, c in issues:
    out.append(f'| {a} | {b} | {c} |')
out.append('')
out.append('## 6. Not checked')
out.append('')
out.append('- The seam table checks names, signatures and file:line. It does not run any T18 to T38 code (none exists) and does not check the behaviour a note describes.')
out.append('- The task notes were scanned as whole text; names that a note only implies (a field read from a dataclass inside a sentence) can be missing from the table. The curated rows cover the notes of every task; the computed rows cover every import of the stub of every unbuilt module.')
out.append('- CONTRACT.md sections 1, 2, 3, 4, 5, 6, 8 and 9 were read for the names above, not line by line; sections 0.2, 10, 11, 12 and 14 were read in full.')
out.append('- The strings of the fixed texts (section 8) were not compared with the built tree: T00 to T17 tests pin them and pass (1,188 collected; the full run was not repeated for this job, only the collection).')
out.append('')

text = '\n'.join(out) + '\n'
(G / 'state.md').write_text(text)
print('headline lines (up to the --- rule):', head_lines, 'total lines:', len(text.split('\n')))
