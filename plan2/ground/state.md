# state: the built tree (T00 to T17) and the seam to T18 to T38

Job `state`, 2026-12-27. Every fact is read from committed text (CONTRACT.md by line, RULES.md, final.json) or comes from a
command whose output is under Evidence. P = `.../scratchpad/plan2`, G = P/ground. Nothing outside G was written; no git was run.

## Files (all under G)
- `t17-state.md`, `t17-api.json`: the map of `ref/analyst-iv-diagnose` (31 modules, 7,425 source lines; 9 test-support files, 1,018 lines;
  `pytest --collect-only -q`: 1,188 tests in 33 files). Per module: lines, docstring line, own / analyst_iv / other imports, public names
  with signatures, dataclass fields, constants with values and line numbers.
- `t18-seam.md`, `t18-seam.json`: the seam table, 156 rows (task, needed name, source, built file:line, verdict, writer action).
  Verdicts: ok 110, differs 26, missing 20. This file prints the 46 rows that are not ok.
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
    imports of the 6 unbuilt modules (readers.changelog.Event, readers.retention.{Cell, RetentionTable}, readers.players.Players,
    cohorts.{ContrastResult, InstallsResult, RetentionCell}, events.{Candidates, Coverage, Relation}, lifecycle.Transition). None is missing.

### C. Stubs of built modules that differ from them (13 of 23; the built module wins, CONTRACT.md:1147-1148)
16. computed_table, decompose, diagnose, draft, gates, hypotheses, inputs, premise, quality, quotes, rank, report, tables: 55 differences
    (21 only in built, 16 missing in built, 7 constants, 7 signatures, 3 field lists, 1 method). The table is under Evidence 2.

### D. The heavy tree (read only): what T18 to T38 derive from
17. Whole-file derivations: `verify_evidence.py` 181 (T18), `figures.py` 694 and `verify_figures.py` 347 (T19), `verify_claims.py` 800 (T20; re-quoted
    whole by T21, T30, T32, T36), `verify.py` 87 (T25); tests 513, 1,080, 1,079, 1,850, 608 lines. Sources of adapted parts only: `report.py` 1,193 (T24),
    `cli.py` 172 (T25), `test_report.py` 2,445, `test_cli.py` 498.
18. `repoint.py --siblings` on a copy, then `check_imports.py`: with the built modules as siblings 22 imports / 50 problems are left; 40 of
    the 50 are modules or names that T18 to T25 create (figures, verify_*); the other 10 are heavy-only names (the same 10 as below). With placeholders for every
    stub module, 8 imports / 10 problems are left, all in tests: `computed.{computed_facts, computed_counts_facts}`, `referee_bridge.{RefereeRun,
    CountsArm, run_counts}`, `readers.csv.read_csv`, `proposers.{Feedback, ProposerResponse}`. The extra files add `readout.run_readout`,
    `referee_bridge.*`, `staging.*`, `computed.P_FLOOR`. `repoint` does not split `from analyst_iv import __version__, cli, report` (heavy test_cli.py:24).

### E. Open issues and where the text disagrees with itself (line numbers; my reading is in `open_issues` of the summary)
19. `support_line`, `data_needs_line`, `fit_line`, `not_supported`: CONTRACT.md:1025 and :1035 give T24 three of them; the T24 note says two
    things; the T29 note adds `support_line` and `data_needs_line`. 20. `reversal_lines` and `looks_line` (above). 21. T28/T35 notes cite the
    design's numbers (9.1, 9.4, 9.5, 4.9); CONTRACT.md has the gates in 7.1 (:660), 7.5 (:722), 7.6 (:767). 22. CONTRACT.md:458, :515, :576-590,
    11.2 row 5 :1069 (`task=`, `map`, `calls`, `origin`) are overridden by section 14 (:1143); a writer must read section 14 first.
    23. `KIND_RULES`: stub (typed fields a kind may fill) differs from the T22 note (what a kind must cite).

---

# Evidence

## 1. Commands run and what they printed

Environment for every run: `PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true`; Python `G/ref/.venv/bin/python`; no git, no network.

| command (from `G/ref/analyst-iv-diagnose`) | result |
|---|---|
| `python -m pytest --collect-only -q` | 1,188 tests in 33 files, 0.72 s (per-file counts in `t17-state.md`, "Test inventory"; they equal RULES 0.2) |
| `python work-state/gen_state.py` (uses astmap.py) over src and tests | 31 modules, 7,425 lines; 9 test-support files, 1,018 lines (`t17-api.json` keys `modules`, `tests_support`) |
| `python work-state/stubcheck.py` (every `from analyst_iv_diagnose...` and `analyst_iv.<own>` import of the 37 stubs) | 170 imports, 152 ok, 18 names of unbuilt modules; none missing |
| `python work-state/diff_stubs.py` (public names and signatures, stub against built) | 23 stubs built, 14 not; 13 of the 23 differ, 55 differences |
| `build_parser()` option strings, run in the built tree | top level: `--help --version -h`; subcommand `diagnose`: `--base --breakdown --current --force --header --help --no-model --out -h` |
| `len(gates.BLOCKER_CODES)`, `quality.CHECK_NAMES` | 23 codes (include `identities_failed`, `lifecycle_basis`, `contrast_not_comparable`, `new_players_not_read`); 7 names (include `players_tie_out`) |
| `python $P/tools/check_imports.py . $P/ground/ref/analyst-iv/src/analyst_iv` (built tree) | 8 imports, 0 problems (`work-state/check_imports.built.txt`) |
| `[MAX_SENTENCES[s] for s in draft.SECTIONS]`, `N_MIN`, `P_MIN_ACT`, `P_REFERENCE` | `[5, 4, 4, 16, 6, 6, 4, 6]`, 4, 1/10, 1/20 |
| `grep -rn case_numbers src tests` | one hit, `tests/case/case_numbers.py:5`, its own docstring; no import (T36 note holds) |
| `repoint.py --siblings` then `check_imports.py heavy <main src>`, three scratch trees under `work-state/repoint/` | section 4 below |

## 2. Stubs of built modules against the built module (`work-state/stub_vs_built.json`)

Stub = `P/contract/src/analyst_iv_diagnose/<file>`, built = `G/ref/analyst-iv-diagnose/src/analyst_iv_diagnose/<file>`. The last column is the line in the built file, or in the stub when the name is missing in built.

| module | name | difference | line |
|---|---|---|---|
| computed_table.py | Computed | fields: stub-only ['events: tuple[Event, ...] = ()', 'relations: tuple[Relation, ...] = ()', 'candidates: tuple[Candidates, ...] = ()', 'coverage: Coverage / None = None', 'lifecycle: tuple[Transition, Transition] / None = None', 'retention: tuple[RetentionCell, ...] = ()', 'installs: tuple[InstallsResult, ...] = ()', 'contrasts: tuple[ ... | 47 |
| computed_table.py | NOT_YET | only in built: constant | 78 |
| computed_table.py | segment_names | only in built: function | 221 |
| computed_table.py | change_texts | only in built: function | 372 |
| computed_table.py | ratio_cells | only in built: function | 530 |
| decompose.py | Analysis | fields: stub-only [] / built-only ['denominators: Mapping[str, Mapping[date, Fraction]]'] | 126 |
| decompose.py | Cell | only in built: constant | 31 |
| decompose.py | Measure | only in built: constant | 32 |
| diagnose.py | LEDGER_CHARACTERS | only in built: constant | 44 |
| draft.py | MAX_PROBLEM_LINES | constant: stub Final[int] = 20  /  built  = 20 | 73 |
| draft.py | Sentence.distinct_cites | method only in built:  | 205 |
| gates.py | CONDITION_TEXTS | missing in built: constant | 222 |
| gates.py | compute_gates | signature: stub (ledger: Ledger, *, header: Header, events: tuple[Event, ...], has_brief: bool) -> Gates  /  built (ledger: Ledger, *, header: Header, events: tuple[object, ...], has_brief: bool) -> Gates | 296 |
| gates.py | REVERSAL_READING | only in built: constant | 123 |
| hypotheses.py | UNREAD_PHRASES | constant: stub Final[tuple[str, ...]] = ("the scope's share was not read", 'retention was not read', 'the retention contrast has too few com  /  built Final[tuple[str, ...]] = (SHARE_NOT_READ, RETENTION_NOT_READ, 'the retention contrast has too few comparable cohort days', 't | 63 |
| hypotheses.py | cause_kind_of | signature: stub (event: Event) -> CauseKind  /  built (event: _Event) -> CauseKind | 235 |
| hypotheses.py | admits_instrumentation | signature: stub (event: Event) -> bool  /  built (event: _Event) -> bool | 240 |
| hypotheses.py | fits_of_event | missing in built: function | 227 |
| hypotheses.py | rivals | missing in built: function | 232 |
| hypotheses.py | distinguishing | missing in built: function | 237 |
| hypotheses.py | SHARE_NOT_READ | only in built: constant | 59 |
| hypotheses.py | RETENTION_NOT_READ | only in built: constant | 60 |
| hypotheses.py | NEW_PLAYERS_NOT_READ | only in built: constant | 61 |
| inputs.py | Kind | only in built: constant | 56 |
| inputs.py | SUFFIX_KINDS | only in built: constant | 58 |
| premise.py | PREMISE_FIELDS | constant: stub Final[tuple[str, ...]] = ('size_quote', 'direction_quote', 'segment_quote', 'cause_quote', 'other_metric_quote')  /  built Final[tuple[str, ...]] = tuple(_ASKS) | 41 |
| premise.py | PREMISE_SCHEMA | constant: stub Final[dict[str, Any]] = {'type': 'object', 'properties': dict.fromkeys(PREMISE_FIELDS, TEXT_SCHEMA), 'required': list(PREMIS  /  built Final[dict[str, Any]] = object_schema(dict.fromkeys(PREMISE_FIELDS, TEXT_SCHEMA)) | 42 |
| premise.py | NOT_STATED | only in built: constant | 62 |
| premise.py | NOT_COMPUTABLE | only in built: constant | 63 |
| premise.py | NO_EVENT | only in built: constant | 64 |
| premise.py | UP_WORDS | only in built: constant | 67 |
| premise.py | DOWN_WORDS | only in built: constant | 70 |
| quality.py | WITHHOLDS | constant: stub Final[Mapping[CheckName, Withhold]] = {'window_shape': Withhold(windows='none', families=(), action=None), 'partial_window': Withhold(wind  /  built Final[Mapping[CheckName, Withhold]] = {'window_shape': Withhold(windows='none', families=(), action=None), 'partial_window': Withhold(wind | 89 |
| quality.py | run_checks | signature: stub (header: Header, windows: Windows, breakdown: Breakdown / None, *, retention: RetentionTable / None=None, changelog: tuple[Event, ...] / None=None, players: Players / None=None) -> tuple[Check, ...]  /  built (header: Header, windows: Windows, breakdown: Breakdown / None, *, retention: object / None=None, changelog: object  ... | 119 |
| quotes.py | MIN_QUOTE_CHARS | constant: stub Final[int] = 8  /  built  = 8 | 16 |
| quotes.py | TEXT_SCHEMA | constant: stub Final[dict[str, Any]] = {'type': 'string'}  /  built dict[str, Any] = {'type': 'string'} | 29 |
| rank.py | series_range | signature: stub (metric: str, win: Literal['W1', 'W0'], seg: str, kind: Kind, daily: Mapping[date, Fraction], windows: Windows, *, age: int / None=None, with_onset: bool=True) -> SeriesRange  /  built (metric: str, win: Literal['W1', 'W0'], seg: str, kind: Kind, daily: Mapping[date, Fraction], windows: Windows, *, denominators: Mapping[dat ... | 180 |
| report.py | Diagnosis | fields: stub-only ['closed: ClosedSets / None', 'kept: DraftReport / None', 'dropped: tuple[Dropped, ...]'] / built-only ['closed: object / None', 'kept: object / None', 'dropped: tuple[object, ...]', 'notes: tuple[str, ...] = ()'] | 77 |
| tables.py | mapping_block | signature: stub (header: Header, closed: ClosedSets / None, *, header_source: str) -> list[str]  /  built (header: Header, closed: object / None, *, header_source: str) -> list[str] | 273 |
| tables.py | reversal_lines | missing in built: function | 64 |
| tables.py | retention_tables | missing in built: function | 74 |
| tables.py | installs_table | missing in built: function | 79 |
| tables.py | lifecycle_table | missing in built: function | 84 |
| tables.py | events_table | missing in built: function | 89 |
| tables.py | looks_line | signature: stub (ledger: Ledger) -> str  /  built (ledger: Ledger) -> list[str] | 575 |
| tables.py | named_cause_row | missing in built: function | 99 |
| tables.py | gate_line | missing in built: function | 104 |
| tables.py | fit_line | missing in built: function | 109 |
| tables.py | support_line | missing in built: function | 114 |
| tables.py | data_needs_line | missing in built: function | 119 |
| tables.py | free_text_notice | missing in built: function | 124 |
| tables.py | not_supported | missing in built: function | 139 |
| tables.py | MARGINAL | only in built: constant | 30 |
| tables.py | RANGE_NOTE | only in built: constant | 115 |
| tables.py | ONSET_SENTENCE | only in built: constant | 135 |

Modules with no difference (the stub is the built file): __init__.py, __main__.py, cli.py, header.py, locations.py, parameters.py, periods.py, readers/__init__.py, readers/breakdown.py, readers/table.py.
Not built: cohorts.py, events.py, figures.py, lifecycle.py, readers/changelog.py, readers/players.py, readers/retention.py, verify.py, verify_binding.py, verify_claims.py, verify_evidence.py, verify_figures.py, verify_gates.py, verify_reasons.py.

## 3. Seam rows that are not ok (all rows: `t18-seam.md`)

| task | needed name | source | built reality | verdict | writer action |
|---|---|---|---|---|---|
| T18 | draft.MAX_CITES | heavy verify_evidence.py:19 imports it from draft; RULES (e) T18 | defined in parameters.py:257 (= 16); draft.py:45 only imports it (draft re-exposes the name) | differs | import from analyst_iv_diagnose.parameters. Heavy rows `twelve-entries-are-allowed` and `the sentence cites 13 entries; at most 12` (test_verify_evidence.py:291, :295) become 16 and 17 |
| T18 | Sentence.from_image, label, test, claim | heavy verify_evidence._images and the sentence() test helper; RULES (e) T18 | draft.py:185 Sentence has 14 fields: id, section, text, cites, kind, metric, windows, segment, event, age, cause_kind, predicts, check, expect, action | missing | drop `_images` and the image rule; adapt the test helper to the 14 fields; cut heavy rows needing from_image |
| T18 | Sentence.section values (heavy uses "observations") | heavy tests build Sentence(section=...) | draft.py:58 SECTIONS = premise, what_moved, range, where, coincides, reasons, conclusions, recommendations | differs | use the eight sections; there is no observations |
| T18 | diagnose.prepare(request, quotes) | T18 writer note (harness: hand-built PremiseQuotes) | diagnose.py:97 prepare(request, premise: PremiseQuotes / None = None) -> Prepared | differs | pass the quotes positionally (the parameter is named `premise`, not `quotes`) |
| T18 | cli.build_parser() flag lookup "in the parser's option strings" | T18 note | cli.py:53; RUN: top-level option strings are only --help, --version, -h; the role flags are on the `diagnose` subparser (--base --breakdown --current --force --header --no-model --out). --brief, --replay, --model, --changelog, --players, --retention are not there yet (T25, T27, T32, T34) | differs | descend into the `diagnose` subparser; look a flag up per role at run time (a role whose flag does not exist yet is not an error of the harness until its task adds it); cli._ROLE_FLAGS (header, breakdown only) is the map to read |
| T18 | tests/rules_harness.py, tests/data/, tests/replays/, tests/conftest fixtures | T18 note | built tests/ holds conftest, blanks, schemas, word, case_data, case/ only | missing | write rules_harness.py new (imports nothing from analyst_iv) |
| T19 | figures.is_blank(char) -> bool | stub figures.py:44; RULES (e) T19, T24 | not built; tables.py:174 `_is_blank(char: str) -> bool` is private (with _IGNORABLE :155, _BRAILLE_BLANK :171) | missing | T19 writes figures.is_blank public; T24 replaces tables._is_blank (RULES (e) T24) |
| T19 | verify_figures.check_figures(report, ledger, closed) | stub verify_figures.py (final shape, contract 10.3 item 1) | heavy signature is (report, ledger, arms: Iterable[str] = ()) | differs | stub wins: `closed: ClosedSets` replaces `arms`; slice 2 has no arms; drop the arms code and the rows that need it |
| T19 | computed.computed_facts, computed_counts_facts; referee_bridge.CountsArm, run_counts | heavy test_verify_figures.py:21-22, test_verify_evidence.py:13 | no such module in slice 2 (check_imports leaves exactly these 6 test imports) | missing | cut the heavy rows that need them (RULES (e) T19) |
| T20 | gates.REASONS, shown_codes, table_not_shown | heavy verify_claims.py:107 (REASONS heavy gates.py:127, shown_codes :319, table_not_shown :312) | none of the three exists in gates.py | missing | write `_why` and `_left_out` from own gates.py (RULES (e) T20 says no note replaces them); name in the section what they read instead |
| T20 | gates.TABLE_NOT_SHOWN | heavy verify_claims.py:107, :615 (`f". {TABLE_NOT_SHOWN}"`) | gates.py:128 Mapping[BlockerCode, tuple[str, str]] (text, clearing); read at gates.py:420 | differs | a literal port prints a dict; index it by blocker code and print text and clearing |
| T20 | Gates.verdict, causal_allowed, causal_blockers, ship_allowed, ship_blockers | heavy verify_claims._causal/_ship/_verdict (verify_claims.py:658-740) | gates.py:278 Gates has checks, range, blockers, premise_state, actions, events only | missing | derive from gates.actions (gates.py:325 allowed_actions) and gates.blockers, or drop the rule; say which |
| T20 | gates.GateVerdict, CAUSAL_BLOCKERS, SHIP_BLOCKERS | heavy test_verify_claims.py:21 | none in gates.py | missing | list the heavy rows that need them and what each becomes or that it goes (RULES (e) T20) |
| T20 | verify_claims.CAUSAL_WORDS, SHIP_WORDS, ship_wording, wording_faults | heavy test_verify_claims.py:30 | stub verify_claims.py has WordClass and WORD_CLASSES (17 classes, forms empty) instead | differs | stub wins: the 17 classes of WORD_CLASSES; check_claims takes (report, ledger, closed, gates), heavy takes (report, ledger, gates) |
| T20 | Sentence(...) constructor `_NO_SENTENCE` (from_image, label, test, claim, section="observations") | heavy verify_claims.py ~751 | draft.py:185 (14 fields) | differs | rebuild the placeholder sentence with the 14 fields |
| T22 | verify_binding.KIND_RULES | stub verify_binding.py: typed fields each kind may fill; T22 note: "what each of the five kinds must cite (contract 8.3)" | not built | differs | stub and note describe two things (fields allowed vs cites required); stub is the final shape (contract 10.3 item 1): keep the stub mapping and put the cite rules in another name |
| T23 | gates.ACTION_RULES "allowed-when column" | T23 note: "each action has an allowed-when column read from gates.ACTION_RULES" | gates.py:49 Mapping[Action, str] of PROSE (e.g. monitor: "the headline is `within` and no check failed"); the logic is in gates.allowed_actions gates.py:325 | differs | do not parse the prose; encode each condition in code (or call allowed_actions on a Gates) and test against the prose |
| T24 | figures.is_blank | RULES (e) T24 | tables.py:155-177 holds private _IGNORABLE, _BRAILLE_BLANK, _is_blank; _controls :187 | differs | import figures.is_blank, delete _is_blank and _IGNORABLE (and _BRAILLE_BLANK if only they use it); keep _controls |
| T24 | tables.mapping_block(header, closed: ClosedSets / None, *, header_source) | contract 10.2 line 1025 | tables.py:273 `closed: object / None` | differs | tighten the annotation, import draft.ClosedSets, change nothing else |
| T24 | report.Diagnosis.closed, kept, dropped | contract 10.2 line 1024 | report.py:77 typed object / None, object / None, tuple[object, ...]; built-only field `notes: tuple[str, ...] = ()` | differs | put ClosedSets / None, DraftReport / None, tuple[Dropped, ...]; keep `notes` (it is in the built tree and tests) |
| T24 | tables.fit_line(ledger, gates, sentence), support_line(sentence, *, fall), not_supported(dropped) | contract 10.2 line 1025 and 10.3 item 3 (line 1035): adder is T24 | none in tables.py (16 public names built, 25 in the stub) | missing | write them at their stub position with the stub signature; see open issue on support_line (T24 note says "NOT added now", T29 note adds it) |
| T24 | tables.looks_line(ledger) -> str | stub tables.py (looks_line) | tables.py:575 returns list[str] | differs | built wins; check callers join lines |
| T24 | tables.reversal_lines | stub tables.py:64 | absent; split_tables (tables.py:426) prints gates.REVERSAL_READING (gates.py:123) itself at tables.py:491-492 | differs | obsolete stub name; no task note uses it; do not write it |
| T25 | Request.max_repairs (contract line 531 `max_repairs=request.max_repairs`) | contract line 531 | main proposers.py:25-29 Request has stage, system, content, schema only | differs | max_repairs is run_draft keyword (default repair.DEFAULT_MAX_REPAIRS, repair.py:24), never an attribute of Request |
| T25 | draft.build_request(ledger, gates, closed) | RULES (e) T25 writes build_request(ledger, gates); contract line 515, stub draft.py:195 take closed | draft.py:566 (ledger, gates, closed) -> Request(stage="draft") | differs | call with three arguments; RULES (e) T25 also writes parse=parse_report, which must be the lambda of contract line 531 (parse_report takes (text, closed)) |
| T25 | verify.run_draft(ledger, gates, closed, proposer, *, max_repairs, on_attempt), verify(report, ledger, gates, closed) | stub verify.py (final shape) | heavy: run_draft(ledger, gates, proposer, *, arms, ...), verify(report, ledger, gates, arms) | differs | stub wins (closed replaces arms) |
| T25 | cli --brief, --replay, --model | T25 note; contract 14.4, 14.5 | cli.py:53 diagnose subparser has none of them; EXIT_MODEL = 4 at cli.py:36 | missing | add; --model defaults to analyst_iv.proposers.DEFAULT_MODEL; AnthropicProposer(model=...) only without --replay and never in a test; ReplayProposer.from_file once (14.4) |
| T25 | tests/replays/clean.json, blockers.json | T25 note | no tests/replays/ in the built tree | missing | objects of lists {"mapping": [...], "draft": [...]}; top-level keys a subset of those two (RULES (e) T25) |
| T25 | heavy test_verify.py imports: tests.clean_export, tests.referee_runs, tests.test_draft.renamed, report.Readout, computed, referee_bridge, readers.csv, Feedback, ProposerResponse | RULES (e) T25 | none exists (check_imports with placeholders leaves 10 problems, all in tests) | missing | keep the 8 tests that use Response, ReplayProposer({"draft": [...]}) and own modules |
| T27 | Computed.events, relations, candidates, coverage | contract 10.2 lines 1011, 1015 | computed_table.py:47 typed tuple[object, ...] / object / None; NOT_YET :78 maps the unbuilt families | differs | put the stub types (Event, Relation, Candidates, Coverage) and the imports; change nothing else; remove the families from NOT_YET |
| T27 | gates.compute_gates(events: tuple[Event, ...]) | contract 10.2 line 1019 | gates.py:296 events: tuple[object, ...]; called with events=() at diagnose.py | differs | tighten; diagnose passes the log events |
| T27 | quality.run_checks(changelog=...) | contract 10.2 line 1021 | quality.py:119 changelog: object / None | differs | tighten to tuple[Event, ...] / None |
| T27 | tables.events_table | stub tables.py:89 | absent | missing | write it (T27 note) |
| T28 | hypotheses.cause_kind_of(event), admits_instrumentation(event) | contract 10.2 line 1020 | hypotheses.py:235, :240 take `_Event` (local Protocol) | differs | import Event, delete _Event (contract 10.3 item 3) |
| T28 | hypotheses.fits_of_event, rivals, distinguishing | stub hypotheses.py:227, :232, :237 | absent (hypotheses.fit :245 exists for the headline) | missing | write at stub position |
| T28 | gates.CONDITION_TEXTS | stub gates.py:222 | absent (Condition :255, EventGate :264, gate_facts :320 exist: T28 note says it adds them) | missing | add CONDITION_TEXTS only; Condition, EventGate and gate_facts exist (gate_facts returns ()) |
| T28 | tables.gate_line(gates, ev, *, final), named_cause_row, free_text_notice, fit_line filled | T28 note | absent | missing | write; the grounding note G.3 is lost: take the text from CONTRACT.md 7.5 (:722) and section 8 |
| T29 | tables.support_line(sentence, *, fall), data_needs_line(check, k_weeks=K_WEEKS) | T29 note | absent | missing | write data_needs_line; support_line depends on the T24 reading (open issue) |
| T32 | Computed.lifecycle; quality.run_checks(players=...) | contract 10.2 lines 1012, 1022 | computed_table.py:47 lifecycle: tuple[object, ...] / None; quality.py:119 players: object / None | differs | tighten to the stub types (Transition pair, Players) |
| T32 | tables.lifecycle_table | stub tables.py:84 | absent | missing | write |
| T32 | cli --players; players metric name | T32 note | not in cli.py | missing | add the flag and _ROLE_FLAGS entry |
| T33 | rank.rank_changes(current, earlier, *, n_min=N_MIN), find_onset(daily, windows, *, direction, k_weeks), series_range | T33 note (cohorts uses them) | rank.py:74, :129, :180; series_range has an extra keyword `denominators` that the stub lacks | differs | use the built signature (stub is the older one) |
| T34 | Computed.retention, installs, contrasts | contract 10.2 line 1010 | computed_table.py:47 tuple[object, ...] | differs | RetentionCell, InstallsResult, ContrastResult from cohorts |
| T34 | quality.run_checks(retention=...) | contract 10.2 line 1023 | quality.py:119 object / None | differs | RetentionTable / None |
| T34 | tables.retention_tables, installs_table | stub tables.py:74, :79 | absent | missing | write |
| T36 | tests/replays/retention.json in main replay format | RULES (e) T36 | no tests/replays/ yet | missing | object of lists; main() with ReplayProposer.from_file |

## 4. The heavy tree, read only (`P/base/analyst-iv/src/analyst_iv`)

| task | heavy file (lines) | tests that travel (lines) | imports left after repoint --siblings (built siblings only) | of which heavy-only (no slice 2 module will have them) |
|---|---|---|---|---|
| T18 | verify_evidence.py (181) | test_verify_evidence.py (513) | `verify_evidence.check_evidence` (its own module); `computed.computed_facts` (test) | `computed.computed_facts`; also the helpers `tests.clean_export`, `tests.referee_runs` (not modules of analyst_iv) |
| T19 | figures.py (694), verify_figures.py (347) | test_figures.py (1,080), test_verify_figures.py (1,079) | `figures.{Figure, Stamp, agrees, entry_figures, readings, scan, scan_dates, scanned_text, spelled_quantities, NumberFormatError, is_blank, read_figure, unescaped}`, `verify_figures.check_figures` | `computed.{computed_facts, computed_counts_facts}`, `referee_bridge.{CountsArm, run_counts}` |
| T20 (T21, T30, T32, T36 re-quote) | verify_claims.py (800) | test_verify_claims.py (1,850) | `figures.{is_blank, readings, unescaped}`; `verify_claims.{check_claims, CAUSAL_WORDS, SHIP_WORDS, ship_wording, wording_faults}`; resolved but missing in own gates: `REASONS`, `shown_codes`, `table_not_shown`, `GateVerdict`, `CAUSAL_BLOCKERS`, `SHIP_BLOCKERS` | the last three word names and the gates names |
| T25 | verify.py (87) | test_verify.py (608) | `verify_claims.check_claims`, `verify_evidence.check_evidence`, `verify_figures.check_figures`; test: `verify_figures`, `verify.{DraftOutcome, run_draft, verify}` | `computed.computed_facts`, `readers.csv.read_csv`, `referee_bridge.RefereeRun`, `proposers.{Feedback, ProposerResponse}`, `report.Readout`, `tests.test_draft.renamed` |
| T24 (adapts parts) | report.py (1,193) | test_report.py (2,445) | `figures.{Figure, agrees, entry_figures, is_blank, scan, scanned_text}` | `computed.P_FLOOR`, `referee_bridge.{SRM_ALPHA, CountsRun, RateView, RefereeRun, CountsArm, FindingView, run_counts}`, `staging.{DataMap, TableSource}`, `proposers.ProposerResponse`; and names that are in slice 2 modules but absent: `gates.{ALLOW_LIST, ALPHA_CEILING, REASONS, p_value_name, shown_codes, table_not_shown, CAVEATS, no_verdict_gates}`, `ledger.{place, sentences}`, `problems.Registered`, `report.{Readout, CAVEAT_TEXT, ENTRY_TEXT_CHARS, NO_RECOMMENDATION, PLAYER_LEVEL_CHECKS, REFEREE_LIMITS}` |
| T25 (adapts parts) | cli.py (172) | test_cli.py (498) | none left except `readout.run_readout`, `referee_bridge.RefereeRefusal`; test: `from analyst_iv import __version__, cli, report` is not rewritten (mixed names) | `readout.run_readout`, `referee_bridge.RefereeRefusal` |

Method: the files were copied to `work-state/repoint/{strict,withph,extra}/analyst-iv-diagnose/heavy/{src,tests}`, `python repoint.py --siblings heavy/src/*.py heavy/tests/*.py` was run from the tree root, then `python check_imports.py heavy <P/ground/ref/analyst-iv/src/analyst_iv>`. "strict": the siblings are the built modules. "withph": empty placeholder modules for every unbuilt stub module are siblings too. "extra": report, cli and their tests, built siblings only. `P/base` was never written.

### 4.1 `check_imports.py`, strict (built siblings only), verbatim

```
src/verify.py:21 analyst_iv.proposers Proposer
src/verify.py:22 analyst_iv.verify_claims check_claims
src/verify.py:23 analyst_iv.verify_evidence check_evidence
src/verify.py:24 analyst_iv.verify_figures check_figures
src/verify_claims.py:105 analyst_iv.figures is_blank readings unescaped
src/verify_figures.py:59 analyst_iv.figures Figure Stamp agrees entry_figures readings scan scan_dates scanned_text spelled_quantities
tests/test_figures.py:14 analyst_iv.figures NumberFormatError agrees entry_figures is_blank read_figure readings scan scan_dates spelled_quantities unescaped
tests/test_verify.py:24 analyst_iv verify_figures
tests/test_verify.py:25 analyst_iv.computed computed_facts
tests/test_verify.py:26 analyst_iv.proposers Feedback ProposerError ProposerResponse ReplayProposer Request
tests/test_verify.py:27 analyst_iv.readers.csv read_csv
tests/test_verify.py:28 analyst_iv.referee_bridge RefereeRun
tests/test_verify.py:29 analyst_iv.verify DraftOutcome run_draft verify
tests/test_verify_claims.py:19 analyst_iv.verify_claims CAUSAL_WORDS SHIP_WORDS check_claims ship_wording wording_faults
tests/test_verify_evidence.py:13 analyst_iv.computed computed_facts
tests/test_verify_evidence.py:14 analyst_iv.verify_evidence check_evidence
tests/test_verify_figures.py:21 analyst_iv figures verify_figures
tests/test_verify_figures.py:22 analyst_iv.computed computed_counts_facts computed_facts
tests/test_verify_figures.py:23 analyst_iv.figures agrees
tests/test_verify_figures.py:24 analyst_iv.figures read_figure
tests/test_verify_figures.py:25 analyst_iv.referee_bridge CountsArm run_counts
tests/test_verify_figures.py:26 analyst_iv.verify_figures check_figures
22 imports, 50 problems
  src/verify.py:22: analyst_iv.verify_claims.check_claims is not in the allowed list
  src/verify.py:23: analyst_iv.verify_evidence.check_evidence is not in the allowed list
  src/verify.py:24: analyst_iv.verify_figures.check_figures is not in the allowed list
  src/verify_claims.py:105: analyst_iv.figures.is_blank is not in the allowed list
  src/verify_claims.py:105: analyst_iv.figures.readings is not in the allowed list
  src/verify_claims.py:105: analyst_iv.figures.unescaped is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.Figure is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.Stamp is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.agrees is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.entry_figures is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.readings is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.scan is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.scan_dates is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.scanned_text is not in the allowed list
  src/verify_figures.py:59: analyst_iv.figures.spelled_quantities is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.NumberFormatError is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.agrees is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.entry_figures is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.is_blank is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.read_figure is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.readings is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.scan is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.scan_dates is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.spelled_quantities is not in the allowed list
  tests/test_figures.py:14: analyst_iv.figures.unescaped is not in the allowed list
  tests/test_verify.py:24: analyst_iv.verify_figures is not in the allowed list
  tests/test_verify.py:25: analyst_iv.computed.computed_facts is not in the allowed list
  tests/test_verify.py:26: analyst_iv.proposers.Feedback is not in the allowed list
  tests/test_verify.py:26: analyst_iv.proposers.ProposerResponse is not in the allowed list
  tests/test_verify.py:27: analyst_iv.readers.csv.read_csv is not in the allowed list
  tests/test_verify.py:28: analyst_iv.referee_bridge.RefereeRun is not in the allowed list
  tests/test_verify.py:29: analyst_iv.verify.DraftOutcome is not in the allowed list
  tests/test_verify.py:29: analyst_iv.verify.run_draft is not in the allowed list
  tests/test_verify.py:29: analyst_iv.verify.verify is not in the allowed list
  tests/test_verify_claims.py:19: analyst_iv.verify_claims.CAUSAL_WORDS is not in the allowed list
  tests/test_verify_claims.py:19: analyst_iv.verify_claims.SHIP_WORDS is not in the allowed list
  tests/test_verify_claims.py:19: analyst_iv.verify_claims.check_claims is not in the allowed list
  tests/test_verify_claims.py:19: analyst_iv.verify_claims.ship_wording is not in the allowed list
  tests/test_verify_claims.py:19: analyst_iv.verify_claims.wording_faults is not in the allowed list
  tests/test_verify_evidence.py:13: analyst_iv.computed.computed_facts is not in the allowed list
  tests/test_verify_evidence.py:14: analyst_iv.verify_evidence.check_evidence is not in the allowed list
  tests/test_verify_figures.py:21: analyst_iv.figures is not in the allowed list
  tests/test_verify_figures.py:21: analyst_iv.verify_figures is not in the allowed list
  tests/test_verify_figures.py:22: analyst_iv.computed.computed_counts_facts is not in the allowed list
  tests/test_verify_figures.py:22: analyst_iv.computed.computed_facts is not in the allowed list
  tests/test_verify_figures.py:23: analyst_iv.figures.agrees is not in the allowed list
  tests/test_verify_figures.py:24: analyst_iv.figures.read_figure is not in the allowed list
  tests/test_verify_figures.py:25: analyst_iv.referee_bridge.CountsArm is not in the allowed list
  tests/test_verify_figures.py:25: analyst_iv.referee_bridge.run_counts is not in the allowed list
  tests/test_verify_figures.py:26: analyst_iv.verify_figures.check_figures is not in the allowed list
```

### 4.2 with placeholder modules for the 14 unbuilt stubs, verbatim

```
src/verify.py:21 analyst_iv.proposers Proposer
tests/test_verify.py:24 analyst_iv.computed computed_facts
tests/test_verify.py:25 analyst_iv.proposers Feedback ProposerError ProposerResponse ReplayProposer Request
tests/test_verify.py:26 analyst_iv.readers.csv read_csv
tests/test_verify.py:27 analyst_iv.referee_bridge RefereeRun
tests/test_verify_evidence.py:13 analyst_iv.computed computed_facts
tests/test_verify_figures.py:21 analyst_iv.computed computed_counts_facts computed_facts
tests/test_verify_figures.py:22 analyst_iv.referee_bridge CountsArm run_counts
8 imports, 10 problems
  tests/test_verify.py:24: analyst_iv.computed.computed_facts is not in the allowed list
  tests/test_verify.py:25: analyst_iv.proposers.Feedback is not in the allowed list
  tests/test_verify.py:25: analyst_iv.proposers.ProposerResponse is not in the allowed list
  tests/test_verify.py:26: analyst_iv.readers.csv.read_csv is not in the allowed list
  tests/test_verify.py:27: analyst_iv.referee_bridge.RefereeRun is not in the allowed list
  tests/test_verify_evidence.py:13: analyst_iv.computed.computed_facts is not in the allowed list
  tests/test_verify_figures.py:21: analyst_iv.computed.computed_counts_facts is not in the allowed list
  tests/test_verify_figures.py:21: analyst_iv.computed.computed_facts is not in the allowed list
  tests/test_verify_figures.py:22: analyst_iv.referee_bridge.CountsArm is not in the allowed list
  tests/test_verify_figures.py:22: analyst_iv.referee_bridge.run_counts is not in the allowed list
```

### 4.3 report.py, cli.py and their tests (built siblings only), problems only

```
14 imports, 27 problems
  src/cli.py:26: analyst_iv.readout.run_readout is not in the allowed list
  src/cli.py:27: analyst_iv.referee_bridge.RefereeRefusal is not in the allowed list
  src/report.py:36: analyst_iv.computed.P_FLOOR is not in the allowed list
  src/report.py:37: analyst_iv.figures.Figure is not in the allowed list
  src/report.py:37: analyst_iv.figures.agrees is not in the allowed list
  src/report.py:37: analyst_iv.figures.entry_figures is not in the allowed list
  src/report.py:37: analyst_iv.figures.is_blank is not in the allowed list
  src/report.py:37: analyst_iv.figures.scan is not in the allowed list
  src/report.py:37: analyst_iv.figures.scanned_text is not in the allowed list
  src/report.py:38: analyst_iv.referee_bridge.SRM_ALPHA is not in the allowed list
  src/report.py:38: analyst_iv.referee_bridge.CountsRun is not in the allowed list
  src/report.py:38: analyst_iv.referee_bridge.RateView is not in the allowed list
  src/report.py:38: analyst_iv.referee_bridge.RefereeRun is not in the allowed list
  src/report.py:39: analyst_iv.staging.DataMap is not in the allowed list
  tests/test_cli.py:24: analyst_iv.cli is not in the allowed list
  tests/test_cli.py:24: analyst_iv.report is not in the allowed list
  tests/test_report.py:26: analyst_iv.figures.agrees is not in the allowed list
  tests/test_report.py:26: analyst_iv.figures.scan is not in the allowed list
  tests/test_report.py:27: analyst_iv.proposers.ProposerResponse is not in the allowed list
  tests/test_report.py:28: analyst_iv.referee_bridge.SRM_ALPHA is not in the allowed list
  tests/test_report.py:28: analyst_iv.referee_bridge.CountsArm is not in the allowed list
  tests/test_report.py:28: analyst_iv.referee_bridge.CountsRun is not in the allowed list
  tests/test_report.py:28: analyst_iv.referee_bridge.FindingView is not in the allowed list
  tests/test_report.py:28: analyst_iv.referee_bridge.RefereeRun is not in the allowed list
  tests/test_report.py:28: analyst_iv.referee_bridge.run_counts is not in the allowed list
  tests/test_report.py:36: analyst_iv.staging.DataMap is not in the allowed list
  tests/test_report.py:36: analyst_iv.staging.TableSource is not in the allowed list
```

Names that the repointed heavy files import from slice 2 modules that exist, checked against the built tree (`work-state/namecheck.heavy.txt`, 140 lines): MISSING are `gates.{REASONS, shown_codes, table_not_shown, CAUSAL_BLOCKERS, SHIP_BLOCKERS, GateVerdict}`, `report.Readout` and `analyst_iv_diagnose.verify_figures` (module). MODULE NOT BUILT are `figures.*`, `verify_*.*`, `verify.*`, and the test helpers `tests.clean_export`, `tests.referee_runs`.

## 5. Where the text disagrees with itself or with the build (also in the summary)

| item | the lines that disagree | my reading |
|---|---|---|
| support_line, data_needs_line, fit_line, not_supported | CONTRACT.md:1025 (row `tables` / T24: late column `fit_line(sentence)`, `support_line(sentence)`, `not_supported(dropped)`) and :1035 (item 3: the adder writes them in stub position). The T24 writer note says "support_line and data_needs_line stubs are NOT added now" and also "Write the functions fit_line, support_line, not_supported". The T29 note says it adds `support_line(sentence)` and `data_needs_line(check)`. The stub signatures are `fit_line(ledger, gates, sentence)` and `support_line(sentence, *, fall)`, not the one-argument forms in the table of :1025. | T24 writes fit_line, support_line and not_supported (contract wins); T29 writes data_needs_line and, if T24 left support_line as a stub-shaped function, fills it. The stub signatures win over the table. |
| tables.reversal_lines | stub tables.py:64; no task note and no contract line names it; built `split_tables` prints `REVERSAL_READING` (tables.py:492). | obsolete stub name; nobody writes it. |
| looks_line | stub `-> str`, built `-> list[str]` (tables.py:575). | built wins (CONTRACT.md:1147-1148). |
| section numbers in notes | T28 and T35 notes cite "9.1", "9.4", "9.5" and "notes G.3"; the grounding notes were lost. CONTRACT.md has the seven conditions in 7.1 (:660), the gate line in 7.5 (:722), blockers in 7.6 (:767); :824 and :846 still say "(contract 9.4)" in their own comments. | take every gate text from CONTRACT.md 7.x and 8; treat note citations as the design numbering. |
| T28 "adds Condition, EventGate, gate_facts" | T28 note; built gates.py has `Condition` :255, `EventGate` :264, `gate_facts` :320 (returns ()) since T07. | T28 adds CONDITION_TEXTS and fills gate_facts and compute_gates; it does not add the classes. |
| KIND_RULES | stub verify_binding.py: typed fields each kind may fill; T22 note: "what each of the five claim kinds must cite (contract 8.3)". | keep the stub mapping; put the cite rules under another name; say so in the section. |
| ACTION_RULES | T23 note: "an allowed-when column read from gates.ACTION_RULES"; built value is prose (gates.py:49). | encode the conditions in code and test them against `allowed_actions`. |
| max_repairs and Request | CONTRACT.md:531 `max_repairs=request.max_repairs`; main `Request` has stage, system, content, schema only (proposers.py:25-29). Section 14.3 (:1160-1166) does not mention it. | max_repairs is a keyword of `run_draft` and `DiagnoseRequest.max_repairs`. |
| build_request arity and parse | RULES (e) T25 writes `build_request(ledger, gates)` and `parse=parse_report`; stub draft.py:195, built draft.py:566 and CONTRACT.md:515, :531 use `(ledger, gates, closed)` and the lambda. | contract and built win. |
| replay and task names | CONTRACT.md:117, :125, :458, :511, :515, :576-590 and 11.2 row 5 (:1069) say `task=`, `map`, `calls`, `origin`; section 14.3 and 14.4 (:1160-1171) say `stage=`, `mapping`, `{"mapping": [...], "draft": [...]}`. | section 14 wins (it says so, :1143); writers of T25 and T36 read it before section 5. |
| T24 and the heavy report.py | needs.md section 1 says T24 "re-quotes report.py (1,193) whole"; final.json T24 has source_files [] and modifies_existing report.py, tables.py, test_report.py; built report.py (425 lines, Origin header) was written by T09. | T24 edits the built report.py; the heavy file is a source for the final-text check and `missing_blockers` only. |
| vocab.UNITS | built `vocab.Unit` has 6 values (percent, fraction, pp, money, percentile, basis_points); `UNITS` lists 4 (vocab.py:22-24). | not a seam; T19 `figures` reads `Unit`. Left as built; not checked against the contract. |

## 6. Not checked

- The seam table checks names, signatures and file:line. It does not run any T18 to T38 code (none exists) and does not check the behaviour a note describes.
- The task notes were scanned as whole text; names that a note only implies (a field read from a dataclass inside a sentence) can be missing from the table. The curated rows cover the notes of every task; the computed rows cover every import of the stub of every unbuilt module.
- CONTRACT.md sections 1, 2, 3, 4, 5, 6, 8 and 9 were read for the names above, not line by line; sections 0.2, 10, 11, 12 and 14 were read in full.
- The strings of the fixed texts (section 8) were not compared with the built tree: T00 to T17 tests pin them and pass (1,188 collected; the full run was not repeated for this job, only the collection).

