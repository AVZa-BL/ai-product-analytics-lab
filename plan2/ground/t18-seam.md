# Seam check: names T18 to T38 need from existing modules, against the BUILT tree

156 rows (98 curated from notes, RULES and runs; 58 computed from the imports of the contract stubs of the unbuilt modules). Verdicts: {'differs': 26, 'ok': 110, 'missing': 20}.
Columns: task | needed name | where the stub or note says it comes from | built reality (file:line) | verdict | what the writer does. A row of the stub-import kind has verdict ok when the name exists in the built module, or when the stub of an unbuilt module defines it and its builder comes before the importer.

| task | needed name | source | built reality | verdict | writer action |
|---|---|---|---|---|---|
| T18 | draft.MAX_CITES | heavy verify_evidence.py:19 imports it from draft; RULES (e) T18 | defined in parameters.py:257 (= 16); draft.py:45 only imports it (draft re-exposes the name) | differs | import from analyst_iv_diagnose.parameters. Heavy rows `twelve-entries-are-allowed` and `the sentence cites 13 entries; at most 12` (test_verify_evidence.py:291, :295) become 16 and 17 |
| T18 | draft.MAX_PROBLEM_LINES, DraftReport, Sentence, first_lines | verify_evidence.py:19 | draft.py:73 (`= 20`, no Final[int] as in the stub), :214, :185, :494 | ok | import as is |
| T18 | ledger.ENTRY_ID, Ledger, is_entry_id | verify_evidence.py:26 | ledger.py:22, :87, :25 | ok | import as is |
| T18 | problems.Problem | verify_evidence.py:27 | problems.py:22 (code, where, message, repairable=True; .line()) | ok | import as is |
| T18 | Sentence.from_image, label, test, claim | heavy verify_evidence._images and the sentence() test helper; RULES (e) T18 | draft.py:185 Sentence has 14 fields: id, section, text, cites, kind, metric, windows, segment, event, age, cause_kind, predicts, check, expect, action | missing | drop `_images` and the image rule; adapt the test helper to the 14 fields; cut heavy rows needing from_image |
| T18 | Sentence.section values (heavy uses "observations") | heavy tests build Sentence(section=...) | draft.py:58 SECTIONS = premise, what_moved, range, where, coincides, reasons, conclusions, recommendations | differs | use the eight sections; there is no observations |
| T18 | diagnose.prepare(request, quotes) | T18 writer note (harness: hand-built PremiseQuotes) | diagnose.py:97 prepare(request, premise: PremiseQuotes / None = None) -> Prepared | differs | pass the quotes positionally (the parameter is named `premise`, not `quotes`) |
| T18 | DiagnoseRequest(...) | T18 note | diagnose.py:63: paths, current, base, no_model, max_repairs, all keyword-only, NO defaults | ok | give all five (no_model=True for the harness; max_repairs=repair.DEFAULT_MAX_REPAIRS) |
| T18 | premise.PremiseQuotes(size, direction, segment, cause, other_metric, paragraph_of) | T18 note | premise.py:85 | ok | build by hand from the case brief |
| T18 | cli.build_parser() flag lookup "in the parser's option strings" | T18 note | cli.py:53; RUN: top-level option strings are only --help, --version, -h; the role flags are on the `diagnose` subparser (--base --breakdown --current --force --header --no-model --out). --brief, --replay, --model, --changelog, --players, --retention are not there yet (T25, T27, T32, T34) | differs | descend into the `diagnose` subparser; look a flag up per role at run time (a role whose flag does not exist yet is not an error of the harness until its task adds it); cli._ROLE_FLAGS (header, breakdown only) is the map to read |
| T18 | draft.parse_report(text, closed) | T18 note | draft.py:443 parse_report(text, closed: ClosedSets) -> DraftReport | ok | heavy took (text) only; pass the ClosedSets of the run |
| T18 | dataclasses.replace(closed, actions=ACTIONS) | T18 note | draft.py:237 ClosedSets (frozen), field `actions` :249; gates.py:39 ACTIONS (7 actions) | ok | as the note says |
| T18 | draft.closed_sets(ledger, header, gates, *, has_brief) | T18/T25 notes | draft.py:252 | ok | use it to build the ClosedSets of a fixture |
| T18 | locations.make(kind, **keys) -> str, locations.parse(text) -> Location | T18 note (location string to ledger id) | locations.py:358, :364 (stub :312, :317) | ok | resolve a location to an id through Ledger.entries; ids are never typed (contract line 27) |
| T18 | tests/recipes.py: computed_table.FILE, label_of; locations.family_of; periods.Windows; tests.case_data.{DAY_PAIR_FLAGS, edited, file_set} | sandbox tests/recipes.py (308 lines) lines 26-30 | computed_table.py:43, :151; locations.py:392; periods.py:64; tests/case_data.py (file_set, edited, DAY_PAIR_FLAGS) all present | ok | recipes.py is NOT in the built tree (copy from P/sandbox/analyst-iv-diagnose/tests/recipes.py; `from analyst_iv.ledger` on its line 26 becomes analyst_iv_diagnose.ledger; 4 lines over 100 chars are wrapped). tests/data/rules/evidence.json (98 lines) also lives only in the sandbox |
| T18 | tests/rules_harness.py, tests/data/, tests/replays/, tests/conftest fixtures | T18 note | built tests/ holds conftest, blanks, schemas, word, case_data, case/ only | missing | write rules_harness.py new (imports nothing from analyst_iv) |
| T18 | ledger.Ledger | stub verify_evidence.py:5 imports it from ledger | ledger.py:87 | ok | import it as the stub does |
| T18 | problems.Problem | stub verify_evidence.py:6 imports it from problems | problems.py:22 | ok | import it as the stub does |
| T18 | draft.DraftReport | stub verify_evidence.py:8 imports it from draft | draft.py:214 | ok | import it as the stub does |
| T19 | figures.is_blank(char) -> bool | stub figures.py:44; RULES (e) T19, T24 | not built; tables.py:174 `_is_blank(char: str) -> bool` is private (with _IGNORABLE :155, _BRAILLE_BLANK :171) | missing | T19 writes figures.is_blank public; T24 replaces tables._is_blank (RULES (e) T24) |
| T19 | vocab.Unit | figures.py:56 | vocab.py:22: 6 values (percent, fraction, pp, money, percentile, basis_points); vocab.UNITS lists only the first 4 | ok | import as is |
| T19 | draft.MAX_PROBLEM_LINES, DraftReport, more_lines | verify_figures.py:59 | draft.py:73, :214, :489 | ok | import as is |
| T19 | ledger.Entry, Ledger; problems.Problem | verify_figures.py:71-72 | ledger.py:61, :87; problems.py:22 | ok | import as is |
| T19 | verify_figures.check_figures(report, ledger, closed) | stub verify_figures.py (final shape, contract 10.3 item 1) | heavy signature is (report, ledger, arms: Iterable[str] = ()) | differs | stub wins: `closed: ClosedSets` replaces `arms`; slice 2 has no arms; drop the arms code and the rows that need it |
| T19 | tests.blanks.RANGES, BRAILLE_BLANK, BLANK_CHARACTERS | test_figures.py:27 | tests/blanks.py present | ok | import as is |
| T19 | computed.computed_facts, computed_counts_facts; referee_bridge.CountsArm, run_counts | heavy test_verify_figures.py:21-22, test_verify_evidence.py:13 | no such module in slice 2 (check_imports leaves exactly these 6 test imports) | missing | cut the heavy rows that need them (RULES (e) T19) |
| T19 | vocab.Unit | stub figures.py:11 imports it from vocab | vocab.py:22 | ok | import it as the stub does |
| T19 | ledger.Ledger | stub verify_figures.py:5 imports it from ledger | ledger.py:87 | ok | import it as the stub does |
| T19 | problems.Problem | stub verify_figures.py:6 imports it from problems | problems.py:22 | ok | import it as the stub does |
| T19 | draft.ClosedSets | stub verify_figures.py:8 imports it from draft | draft.py:237 | ok | import it as the stub does |
| T19 | draft.DraftReport | stub verify_figures.py:8 imports it from draft | draft.py:214 | ok | import it as the stub does |
| T20 | gates.REASONS, shown_codes, table_not_shown | heavy verify_claims.py:107 (REASONS heavy gates.py:127, shown_codes :319, table_not_shown :312) | none of the three exists in gates.py | missing | write `_why` and `_left_out` from own gates.py (RULES (e) T20 says no note replaces them); name in the section what they read instead |
| T20 | gates.TABLE_NOT_SHOWN | heavy verify_claims.py:107, :615 (`f". {TABLE_NOT_SHOWN}"`) | gates.py:128 Mapping[BlockerCode, tuple[str, str]] (text, clearing); read at gates.py:420 | differs | a literal port prints a dict; index it by blocker code and print text and clearing |
| T20 | Gates.verdict, causal_allowed, causal_blockers, ship_allowed, ship_blockers | heavy verify_claims._causal/_ship/_verdict (verify_claims.py:658-740) | gates.py:278 Gates has checks, range, blockers, premise_state, actions, events only | missing | derive from gates.actions (gates.py:325 allowed_actions) and gates.blockers, or drop the rule; say which |
| T20 | gates.GateVerdict, CAUSAL_BLOCKERS, SHIP_BLOCKERS | heavy test_verify_claims.py:21 | none in gates.py | missing | list the heavy rows that need them and what each becomes or that it goes (RULES (e) T20) |
| T20 | verify_claims.CAUSAL_WORDS, SHIP_WORDS, ship_wording, wording_faults | heavy test_verify_claims.py:30 | stub verify_claims.py has WordClass and WORD_CLASSES (17 classes, forms empty) instead | differs | stub wins: the 17 classes of WORD_CLASSES; check_claims takes (report, ledger, closed, gates), heavy takes (report, ledger, gates) |
| T20 | figures.is_blank, readings, unescaped | verify_claims.py:106 | created by T19 | ok | T20 depends on T19 |
| T20 | draft.MAX_PROBLEM_LINES, DraftReport, Sentence; ledger.Ledger; problems.Problem | verify_claims.py:105, :108-109 | draft.py:73, :214, :185; ledger.py:87; problems.py:22 | ok | import as is |
| T20 | Sentence(...) constructor `_NO_SENTENCE` (from_image, label, test, claim, section="observations") | heavy verify_claims.py ~751 | draft.py:185 (14 fields) | differs | rebuild the placeholder sentence with the 14 fields |
| T20 | ledger.Ledger | stub verify_claims.py:14 imports it from ledger | ledger.py:87 | ok | import it as the stub does |
| T20 | problems.Problem | stub verify_claims.py:15 imports it from problems | problems.py:22 | ok | import it as the stub does |
| T20 | draft.ClosedSets | stub verify_claims.py:17 imports it from draft | draft.py:237 | ok | import it as the stub does |
| T20 | draft.DraftReport | stub verify_claims.py:17 imports it from draft | draft.py:214 | ok | import it as the stub does |
| T20 | gates.Gates | stub verify_claims.py:18 imports it from gates | gates.py:278 | ok | import it as the stub does |
| T21 | premise entries size_agrees, direction_agrees, other_metric_agrees | T21 note (D18 agree words) | locations.py:184-194 family `premise` (stats size_agrees, direction_agrees, other_metric_agrees, each class "words") | ok | read through locations.make("premise", ...) then ledger; yes/no/not_computable text is premise.py:62-64 NOT_STATED, NOT_COMPUTABLE, NO_EVENT |
| T21 | hypotheses.CAUSE_KINDS, CAUSE_TABLE, PRODUCT_CHECKS; quality.SHORT_NAMES | T21 note (closed-world lemma tables: cause kind class; short names of the data checks) | hypotheses.py:37, :118, :58; quality.py:42 | ok | read them; do not copy the lists |
| T22 | verify_binding.KIND_RULES | stub verify_binding.py: typed fields each kind may fill; T22 note: "what each of the five kinds must cite (contract 8.3)" | not built | differs | stub and note describe two things (fields allowed vs cites required); stub is the final shape (contract 10.3 item 1): keep the stub mapping and put the cite rules in another name |
| T22 | draft.SECTION_RULES, SectionRule(kinds, may_cite), Kind, KINDS | T22 note (table 7.2: kinds allowed per section) | draft.py:124, :117, :68, :69. may_cite is None for reasons, conclusions, recommendations | ok | read it; the test types the 7.2 table from the contract |
| T22 | parameters.MAX_SENTENCES (caps 5, 4, 4, 16, 6, 6, 4, 6) | T22 note (oracle 16) | parameters.py:260 (dict by section); RUN: values in SECTIONS order are [5, 4, 4, 16, 6, 6, 4, 6] | ok | caps are checked by draft.check_sizes (draft.py:472), not here: no new check |
| T22 | verify_binding.check_binding(report, ledger, closed) | stub verify_binding.py | not built; ClosedSets draft.py:237 (sections, metrics, segments, events, offered_events, ages, dimensions, read_sources, audit_sources, actions) | ok | as the stub |
| T22 | ledger.Ledger | stub verify_binding.py:8 imports it from ledger | ledger.py:87 | ok | import it as the stub does |
| T22 | problems.Problem | stub verify_binding.py:9 imports it from problems | problems.py:22 | ok | import it as the stub does |
| T22 | draft.ClosedSets | stub verify_binding.py:11 imports it from draft | draft.py:237 | ok | import it as the stub does |
| T22 | draft.DraftReport | stub verify_binding.py:11 imports it from draft | draft.py:214 | ok | import it as the stub does |
| T22 | draft.Kind | stub verify_binding.py:11 imports it from draft | draft.py:68 | ok | import it as the stub does |
| T23 | gates.ACTION_RULES "allowed-when column" | T23 note: "each action has an allowed-when column read from gates.ACTION_RULES" | gates.py:49 Mapping[Action, str] of PROSE (e.g. monitor: "the headline is `within` and no check failed"); the logic is in gates.allowed_actions gates.py:325 | differs | do not parse the prose; encode each condition in code (or call allowed_actions on a Gates) and test against the prose |
| T23 | parameters.N_MIN, P_MIN_ACT, P_REFERENCE | T23 note (never hard-coded) | parameters.py:247-249: N_MIN = 4, P_MIN_ACT = 1/10, P_REFERENCE = 5/100 (= 1/20) | ok | import them |
| T23 | Gates.range (RangeView.position, n, p_min), Gates.premise_state, Gates.checks | T23 note (D8 gate part, D18) | gates.py:244, :278 | ok | read as is |
| T23 | verify_reasons.conditions_on_kept_set(report, gates) | T23 and T25 notes | not built (stub verify_reasons.py) | ok | T25 calls it on the kept set |
| T23 | EventGate / Condition fields used by the investigate-before-rival order rule | T23 and T29 notes | gates.py:255, :264 exist; Gates.events is () until T28 | ok | state-4 only; the order rule is T29 |
| T23 | ledger.Ledger | stub verify_gates.py:9 imports it from ledger | ledger.py:87 | ok | import it as the stub does |
| T23 | problems.Problem | stub verify_gates.py:10 imports it from problems | problems.py:22 | ok | import it as the stub does |
| T23 | draft.DraftReport | stub verify_gates.py:12 imports it from draft | draft.py:214 | ok | import it as the stub does |
| T23 | gates.Gates | stub verify_gates.py:13 imports it from gates | gates.py:278 | ok | import it as the stub does |
| T23 | ledger.Ledger | stub verify_reasons.py:8 imports it from ledger | ledger.py:87 | ok | import it as the stub does |
| T23 | problems.Problem | stub verify_reasons.py:9 imports it from problems | problems.py:22 | ok | import it as the stub does |
| T23 | draft.ClosedSets | stub verify_reasons.py:11 imports it from draft | draft.py:237 | ok | import it as the stub does |
| T23 | draft.DraftReport | stub verify_reasons.py:11 imports it from draft | draft.py:214 | ok | import it as the stub does |
| T23 | gates.Gates | stub verify_reasons.py:12 imports it from gates | gates.py:278 | ok | import it as the stub does |
| T24 | figures.is_blank | RULES (e) T24 | tables.py:155-177 holds private _IGNORABLE, _BRAILLE_BLANK, _is_blank; _controls :187 | differs | import figures.is_blank, delete _is_blank and _IGNORABLE (and _BRAILLE_BLANK if only they use it); keep _controls |
| T24 | tables.mapping_block(header, closed: ClosedSets / None, *, header_source) | contract 10.2 line 1025 | tables.py:273 `closed: object / None` | differs | tighten the annotation, import draft.ClosedSets, change nothing else |
| T24 | report.Diagnosis.closed, kept, dropped | contract 10.2 line 1024 | report.py:77 typed object / None, object / None, tuple[object, ...]; built-only field `notes: tuple[str, ...] = ()` | differs | put ClosedSets / None, DraftReport / None, tuple[Dropped, ...]; keep `notes` (it is in the built tree and tests) |
| T24 | tables.fit_line(ledger, gates, sentence), support_line(sentence, *, fall), not_supported(dropped) | contract 10.2 line 1025 and 10.3 item 3 (line 1035): adder is T24 | none in tables.py (16 public names built, 25 in the stub) | missing | write them at their stub position with the stub signature; see open issue on support_line (T24 note says "NOT added now", T29 note adds it) |
| T24 | tables.looks_line(ledger) -> str | stub tables.py (looks_line) | tables.py:575 returns list[str] | differs | built wins; check callers join lines |
| T24 | tables.reversal_lines | stub tables.py:64 | absent; split_tables (tables.py:426) prints gates.REVERSAL_READING (gates.py:123) itself at tables.py:491-492 | differs | obsolete stub name; no task note uses it; do not write it |
| T24 | report.render_markdown, render_json, missing_blockers, write_outputs; report._default converts only Fraction | T24 note; T09 note 7 | report.py:103, :342, :380, :393 | ok | extend _default if a later type in RangeView/EventGate is not a JSON value |
| T24 | tables.escape_prose, code_span, blocker_line, not_shown | T24 note (final-text check) | tables.py:197, :209, :584, :592 | ok | use them; the final-text check is written new in T24 |
| T25 | repair.run_with_repairs(request, proposer, *, parse, check, max_repairs, on_attempt) | RULES (e) T25; contract 14.3 | repair.py:69; parse is Callable[[str], T] | ok | wrap: parse=lambda text: parse_report(text, closed) (contract line 531) |
| T25 | Request.max_repairs (contract line 531 `max_repairs=request.max_repairs`) | contract line 531 | main proposers.py:25-29 Request has stage, system, content, schema only | differs | max_repairs is run_draft keyword (default repair.DEFAULT_MAX_REPAIRS, repair.py:24), never an attribute of Request |
| T25 | draft.build_request(ledger, gates, closed) | RULES (e) T25 writes build_request(ledger, gates); contract line 515, stub draft.py:195 take closed | draft.py:566 (ledger, gates, closed) -> Request(stage="draft") | differs | call with three arguments; RULES (e) T25 also writes parse=parse_report, which must be the lambda of contract line 531 (parse_report takes (text, closed)) |
| T25 | verify.run_draft(ledger, gates, closed, proposer, *, max_repairs, on_attempt), verify(report, ledger, gates, closed) | stub verify.py (final shape) | heavy: run_draft(ledger, gates, proposer, *, arms, ...), verify(report, ledger, gates, arms) | differs | stub wins (closed replaces arms) |
| T25 | repair.DEFAULT_MAX_REPAIRS, Attempt, AttemptLog; draft.Dropped; analyst_iv.proposers.Proposer | stub verify.py imports | repair.py:24, :37, :47; draft.py:229; main proposers.py (Proposer protocol) | ok | import as is |
| T25 | premise.run_premise(brief, proposer, *, metric, max_repairs, on_attempt=None) -> (PremiseQuotes, AttemptLog) | T25 note | premise.py:176 | ok | stage name is "mapping" (contract 14.3), not `map` |
| T25 | diagnose.run_diagnosis(request, proposer=None, *, on_attempt=None) | T25 note (+60) | diagnose.py:165: does not call the model yet; compute_gates is called with events=(); `_read_premise` :219 | ok | T25 adds premise, gates, closed_sets (draft.py:252), run_draft, Diagnosis with kept and dropped |
| T25 | cli --brief, --replay, --model | T25 note; contract 14.4, 14.5 | cli.py:53 diagnose subparser has none of them; EXIT_MODEL = 4 at cli.py:36 | missing | add; --model defaults to analyst_iv.proposers.DEFAULT_MODEL; AnthropicProposer(model=...) only without --replay and never in a test; ReplayProposer.from_file once (14.4) |
| T25 | report.Diagnosis.replay_origin | T25 note ("stays a field") | report.py:77 field replay_origin: str / None = None | ok | set "hand-written" when --replay is given |
| T25 | tests/replays/clean.json, blockers.json | T25 note | no tests/replays/ in the built tree | missing | objects of lists {"mapping": [...], "draft": [...]}; top-level keys a subset of those two (RULES (e) T25) |
| T25 | heavy test_verify.py imports: tests.clean_export, tests.referee_runs, tests.test_draft.renamed, report.Readout, computed, referee_bridge, readers.csv, Feedback, ProposerResponse | RULES (e) T25 | none exists (check_imports with placeholders leaves 10 problems, all in tests) | missing | keep the 8 tests that use Response, ReplayProposer({"draft": [...]}) and own modules |
| T25 | ledger.Ledger | stub verify.py:8 imports it from ledger | ledger.py:87 | ok | import it as the stub does |
| T25 | problems.Problem | stub verify.py:9 imports it from problems | problems.py:22 | ok | import it as the stub does |
| T25 | repair.DEFAULT_MAX_REPAIRS | stub verify.py:11 imports it from repair | repair.py:24 | ok | import it as the stub does |
| T25 | repair.Attempt | stub verify.py:11 imports it from repair | repair.py:37 | ok | import it as the stub does |
| T25 | repair.AttemptLog | stub verify.py:11 imports it from repair | repair.py:47 | ok | import it as the stub does |
| T25 | draft.ClosedSets | stub verify.py:13 imports it from draft | draft.py:237 | ok | import it as the stub does |
| T25 | draft.DraftReport | stub verify.py:13 imports it from draft | draft.py:214 | ok | import it as the stub does |
| T25 | draft.Dropped | stub verify.py:13 imports it from draft | draft.py:229 | ok | import it as the stub does |
| T25 | gates.Gates | stub verify.py:14 imports it from gates | gates.py:278 | ok | import it as the stub does |
| T26 | rank.OnsetResult; decompose.AdditiveSplit; periods.Windows; parameters.EventKind; readers.table.Table | stubs events.py, readers/changelog.py | rank.py:38; decompose.py:52; periods.py:64; parameters.py:24; readers/table.py:33 | ok | import as is |
| T26 | rank.OnsetResult values passed to events.relations | T26 note | rank.py:38 OnsetResult; find_onset rank.py:129 | ok | as the note says |
| T26 | decompose.AdditiveSplit | stub events.py:14 imports it from decompose | decompose.py:52 | ok | import it as the stub does |
| T26 | periods.Windows | stub events.py:15 imports it from periods | periods.py:64 | ok | import it as the stub does |
| T26 | rank.OnsetResult | stub events.py:16 imports it from rank | rank.py:38 | ok | import it as the stub does |
| T26 | readers.changelog.Event | stub events.py:17 imports it from readers.changelog | module readers.changelog is built by T26 | ok | stub defines it; built by T26, which is before this task |
| T26 | parameters.EventKind | stub readers/changelog.py:8 imports it from parameters | parameters.py:24 | ok | import it as the stub does |
| T26 | readers.table.Table | stub readers/changelog.py:9 imports it from readers.table | readers/table.py:33 | ok | import it as the stub does |
| T27 | Computed.events, relations, candidates, coverage | contract 10.2 lines 1011, 1015 | computed_table.py:47 typed tuple[object, ...] / object / None; NOT_YET :78 maps the unbuilt families | differs | put the stub types (Event, Relation, Candidates, Coverage) and the imports; change nothing else; remove the families from NOT_YET |
| T27 | gates.compute_gates(events: tuple[Event, ...]) | contract 10.2 line 1019 | gates.py:296 events: tuple[object, ...]; called with events=() at diagnose.py | differs | tighten; diagnose passes the log events |
| T27 | quality.run_checks(changelog=...) | contract 10.2 line 1021 | quality.py:119 changelog: object / None | differs | tighten to tuple[Event, ...] / None |
| T27 | tables.events_table | stub tables.py:89 | absent | missing | write it (T27 note) |
| T27 | gates.compute_gates blockers of the log (five log blockers) | T27 note | text and clearing input already in gates.TABLE_NOT_SHOWN; production missing | ok | produce them |
| T28 | hypotheses.cause_kind_of(event), admits_instrumentation(event) | contract 10.2 line 1020 | hypotheses.py:235, :240 take `_Event` (local Protocol) | differs | import Event, delete _Event (contract 10.3 item 3) |
| T28 | hypotheses.fits_of_event, rivals, distinguishing | stub hypotheses.py:227, :232, :237 | absent (hypotheses.fit :245 exists for the headline) | missing | write at stub position |
| T28 | gates.CONDITION_TEXTS | stub gates.py:222 | absent (Condition :255, EventGate :264, gate_facts :320 exist: T28 note says it adds them) | missing | add CONDITION_TEXTS only; Condition, EventGate and gate_facts exist (gate_facts returns ()) |
| T28 | tables.gate_line(gates, ev, *, final), named_cause_row, free_text_notice, fit_line filled | T28 note | absent | missing | write; the grounding note G.3 is lost: take the text from CONTRACT.md 7.5 (:722) and section 8 |
| T28 | hypotheses.UNREAD_PHRASES | T28/T35 | hypotheses.py:63 built from SHARE_NOT_READ, RETENTION_NOT_READ, NEW_PLAYERS_NOT_READ (:59-61) | ok | reuse the constants |
| T29 | tables.support_line(sentence, *, fall), data_needs_line(check, k_weeks=K_WEEKS) | T29 note | absent | missing | write data_needs_line; support_line depends on the T24 reading (open issue) |
| T29 | draft.closed_sets gains ev members; ClosedSets.offered_events | T29 note | draft.py:237 ClosedSets already has `events` and `offered_events`; gates.offered_events :345 | ok | add the run_check shape fields (draft.Expect :173 exists) |
| T29 | parameters.SHARE_PERCENT, DURATION_WEEKS, WITHIN_DAYS, READ_SOURCES, AUDIT_SOURCES | T29 note | parameters.py:274-289 (all present; imported at draft.py:35-50) | ok | import |
| T30 | verify_binding.py and verify_claims.py edits | T30 note | files built by T22 and T20/T21 | ok | edit only |
| T31 | readers.table.Table; header.Aggregation, HeadlineKind; periods.Basis, Windows | stubs readers/players.py, lifecycle.py | readers/table.py:33; header.py:24-25; periods.py:10, :64 | ok | import as is |
| T31 | errors.InputError | T31 note | errors.py:10 | ok | import |
| T31 | header.Aggregation | stub lifecycle.py:10 imports it from header | header.py:24 | ok | import it as the stub does |
| T31 | header.HeadlineKind | stub lifecycle.py:10 imports it from header | header.py:25 | ok | import it as the stub does |
| T31 | periods.Basis | stub lifecycle.py:11 imports it from periods | periods.py:10 | ok | import it as the stub does |
| T31 | periods.Windows | stub lifecycle.py:11 imports it from periods | periods.py:64 | ok | import it as the stub does |
| T31 | readers.players.Players | stub lifecycle.py:12 imports it from readers.players | module readers.players is built by T31 | ok | stub defines it; built by T31, which is before this task |
| T31 | readers.table.Table | stub readers/players.py:7 imports it from readers.table | readers/table.py:33 | ok | import it as the stub does |
| T32 | Computed.lifecycle; quality.run_checks(players=...) | contract 10.2 lines 1012, 1022 | computed_table.py:47 lifecycle: tuple[object, ...] / None; quality.py:119 players: object / None | differs | tighten to the stub types (Transition pair, Players) |
| T32 | gates blockers identities_failed, lifecycle_basis; check players_tie_out | T32 note | RUN: both codes in gates.BLOCKER_CODES (23 codes); players_tie_out in quality.CHECK_NAMES (quality.py:32) | ok | produce the blockers |
| T32 | tables.lifecycle_table | stub tables.py:84 | absent | missing | write |
| T32 | cli --players; players metric name | T32 note | not in cli.py | missing | add the flag and _ROLE_FLAGS entry |
| T33 | errors.InputError | RULES (e) T33 | errors.py:10 | ok | import analyst_iv_diagnose.errors, never analyst_iv.errors |
| T33 | rank.rank_changes(current, earlier, *, n_min=N_MIN), find_onset(daily, windows, *, direction, k_weeks), series_range | T33 note (cohorts uses them) | rank.py:74, :129, :180; series_range has an extra keyword `denominators` that the stub lacks | differs | use the built signature (stub is the older one) |
| T33 | rank.Direction, SeriesRange; header.Header; periods.Windows | stub cohorts.py | rank.py:17, :58; header.py:75; periods.py:64 | ok | import as is |
| T33 | header.Header | stub cohorts.py:12 imports it from header | header.py:75 | ok | import it as the stub does |
| T33 | periods.Windows | stub cohorts.py:13 imports it from periods | periods.py:64 | ok | import it as the stub does |
| T33 | rank.Direction | stub cohorts.py:14 imports it from rank | rank.py:17 | ok | import it as the stub does |
| T33 | rank.OnsetResult | stub cohorts.py:14 imports it from rank | rank.py:38 | ok | import it as the stub does |
| T33 | rank.SeriesRange | stub cohorts.py:14 imports it from rank | rank.py:58 | ok | import it as the stub does |
| T33 | readers.changelog.Event | stub cohorts.py:15 imports it from readers.changelog | module readers.changelog is built by T26 | ok | stub defines it; built by T26, which is before this task |
| T33 | readers.retention.Cell | stub cohorts.py:16 imports it from readers.retention | module readers.retention is built by T33 | ok | stub defines it; built by T33, which is before this task |
| T33 | readers.retention.RetentionTable | stub cohorts.py:16 imports it from readers.retention | module readers.retention is built by T33 | ok | stub defines it; built by T33, which is before this task |
| T33 | header.Header | stub readers/retention.py:9 imports it from header | header.py:75 | ok | import it as the stub does |
| T33 | readers.table.Table | stub readers/retention.py:10 imports it from readers.table | readers/table.py:33 | ok | import it as the stub does |
| T34 | Computed.retention, installs, contrasts | contract 10.2 line 1010 | computed_table.py:47 tuple[object, ...] | differs | RetentionCell, InstallsResult, ContrastResult from cohorts |
| T34 | quality.run_checks(retention=...) | contract 10.2 line 1023 | quality.py:119 object / None | differs | RetentionTable / None |
| T34 | tables.retention_tables, installs_table | stub tables.py:74, :79 | absent | missing | write |
| T34 | cli --retention; premise retention_metric, retention_change_pp | T34/T35 notes | premise.read_premise already takes retention_metric and retention_change_pp (premise.py:205-206 (read_premise parameters)) | ok | pass them |
| T35 | hypotheses.fit(ledger, predicts, *, scope, event, headline_kind) | T35 note (+30) | hypotheses.py:245 | ok | add the contrast, retention and installs paths |
| T35 | hypotheses.Fit, FitState, FIT_STATES, UNREAD_PHRASES | T35 note | hypotheses.py:203, :35, :51, :63 | ok | cannot_say phrases must equal UNREAD_PHRASES entries |
| T35 | premise.read_premise other_metric_agrees | T35 note (+10) | premise.py:197 read_premise; NOT_COMPUTABLE :63 | ok | compute yes/no when the quote names the retention metric |
| T36 | draft retention paragraph; retention metric names in ClosedSets | T36 note (+20) | draft.py _SYSTEM :509, _ASK :563; ClosedSets.metrics :239 | ok | edit |
| T36 | tests/case/case_numbers.py deleted by the Step 6 commit | T36 note ("a grep that finds no import of it") | RUN: grep finds it only in its own docstring (tests/case/case_numbers.py:5); no import in src or tests | ok | git rm it; grep as the note says |
| T36 | tests/replays/retention.json in main replay format | RULES (e) T36 | no tests/replays/ yet | missing | object of lists; main() with ReplayProposer.from_file |
| T37 | README imported-names list (9 names) | RULES (e) T37, (a1) | check_imports.py enforces the same 9 (analyst_iv.__version__ and 8 names of proposers) | ok | fenced list, one module per line |
| T38 | live run (manual) | T38 note | no code; AnthropicProposer in main proposers.py | ok | owner supplies key and spend limit; bound is 6 propose() calls (RULES (e) T38) |
