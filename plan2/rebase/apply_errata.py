"""Apply the lead's errata (from the two reviews) to RULES.md. Each old text must occur exactly once."""
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text()
edits = []

def e(old, new):
    edits.append((old, new))

e("""Binding on every writer who re-bases T00 to T17 onto main's slice 1 and builds T18 to T38. Written by
the architect of the re-base. Read it whole before touching a section.""",
"""Binding on every writer who re-bases T00 to T17 onto main's slice 1 and builds T18 to T38. Written by
the architect of the re-base and corrected by the lead after two adversarial reviews (`review-imports.md`,
`review-designs.md`; every correction below is marked "(lead)"). The ledger decision (b1) is written for
option A and stays open as an owner question until the owner answers; no file below depends on it except
the four named in b1. Read it whole before touching a section.""")

e("""| | `Request` | `:25` | T09 | `repair.py`, `draft.py` (T16), `premise.py` (T17) | The request. Its field is `stage` (`mapping` or `draft`), not `task`. |""",
"""| | `Request` | `:25` | T09 | `repair.py`, `draft.py` (T16), `premise.py` (T17) | The request. A frozen, keyword-only dataclass (`Request("mapping", ...)` raises `TypeError`); its fields are `stage` (`mapping` or `draft`), `system`, `content`, `schema` (lead). |""")
e("""| | `Response` | `:33` | T09 | `repair.py`; `test_report.py` | `Response(text, model=None)`; there is no `usage`. |""",
"""| | `Response` | `:33` | T09 | `repair.py`; `test_report.py` | `Response(*, text, model=None)`, a frozen, keyword-only dataclass (`Response("x")` raises `TypeError`, run by the reviewer); there is no `usage` (lead). |""")
e("""| | `text_block` | `:42` | T09 | `repair.py` (the repair feedback block) | The content block type of the SDK. |""",
"""| | `text_block` | `:42` | T09 | `repair.py` (the repair feedback block) | A function that builds one text content block (a plain dict), not a type (lead). |""")

e("""`analyst_iv.ledger` (b1), `draft`, `mapping`, `verify`, `report`, `readout`, `referee_bridge`
(Referee, numpy, scipy and yaml stay out of slice 2).""",
"""`analyst_iv.ledger` (b1), and `draft`, `verify`, `report` (they load with Referee, numpy, scipy and yaml blocked,
measured by the reviewer, but slice 2 owns modules of the same names with another shape and content, so there is
nothing to import them for), and `mapping`, `readout`, `cli`, `referee_bridge` (yaml or Referee stay out of
slice 2) (lead).""")

e("""## (b) Two decisions""", """## (b) Three decisions""")

e("""It is an owner choice (see
`owner_questions`). If the owner picks B, exactly four things change, and nothing else:
`ledger.py` and `tests/test_ledger.py` (replaced by the analyst's files), `ALLOWED` in `check_imports.py`
(adds `analyst_iv.ledger`: `Entry`, `Ledger`), and `IMPORTED` in `test_independence.py` (gains `"ledger"`).
Sections (a1), (a2), (f) and REV8 item 4 are then re-issued; the 18 sections do not change, because
they import `analyst_iv_diagnose.ledger` either way.""",
"""It is an owner choice (see
`owner_questions`). **If the owner picks B, more than four things change (lead; the first version of this
paragraph said "exactly four" and was wrong: the reviewer swapped the analyst's files into a copy of the reference tree
and the suite gave 4 failed, 1,189 passed).** The analyst's `Ledger` has no public `entries` tuple (read by
`tests/test_diagnose.py:97,101` and `tests/test_inputs.py:324,358`), and its `ledger.py` lacks `ENTRY_ID` and
`is_entry_id` (T18's `verify_evidence.py` imports both). So B needs, in addition to the analyst's three files
(`ledger.py`, `vocab.py`, `tests/test_ledger.py`): a public `entries` property and the two missing names in B's `ledger.py`;
`ALLOWED` in `check_imports.py` (adds `analyst_iv.ledger`: `Entry`, `Ledger`); `IMPORTED` in `test_independence.py`
(gains `"ledger"`); the collected counts (the ledger file has 12 tests, not 7, so 1,188 becomes 1,193); the
T37 README import list; and REV8 items 5, 7, 8, 16, 34, 43. The 18 sections change only where they quote those files.
The swap has to be re-run and its number quoted before B is adopted.""")

e("""there is no `usage`, no token count, no `subject`;""",
"""there is no `usage`, no token count, no `subject` (and no cost anywhere: the console limit is the ceiling, see e T38);""")

e("""- `readers/text.py`: `read_text` no longer types a paragraph with `figures.read_figure`, nor counts
  `MAX_FACTS`.""",
"""- `readers/text.py`: `read_text` no longer types a paragraph with `figures.read_figure`, nor counts
  `MAX_FACTS` (the reviewer ran the consequence, h-13: the heavy reader refused a brief of more than 3,000 facts at read
  time; now 400,000 one-letter paragraphs, 1.2 MB, build a 250 MB ledger and a 19-million-character render before the only
  remaining bound, `LEDGER_CHARACTERS = 400_000`, is looked at, and the door cap is 20 MB per file; a normal brief is
  unaffected) (lead).""")

e("""| `tests/test_report.py` | helpers `attempt(...)` build `Attempt(..., response=Response(text, model="replay"))` and `log(stage, *attempts)`;""",
"""| `tests/test_report.py` | helpers `attempt(...)` build `Attempt(..., response=Response(text=text, model="replay"))` (`Response` is keyword-only) and `log(stage, *attempts)`;""")

e("""7. **How a heavy-derived file is produced (T18 to T38):** take the heavy file, apply the old section's `copy`
   diff if the old task had one (T19), then `repoint.py` (d0), then add the header, then run the check.""",
"""7. **How a heavy-derived file is produced (T18 to T38):** take the heavy file, apply the old section's `copy`
   diff if the old task had one (T19), then `repoint.py` (d0), then add the header, then run the check.
   (lead) `repoint.py` re-points the eight modules of (a2) and, with `--siblings`, every other module name of the
   package that the file imports in the form `from analyst_iv.<m> import` or `from analyst_iv import <m>, ...` for a
   `<m>` that exists in the scratch tree's `src/analyst_iv_diagnose/` (draft, figures, gates, parameters, verify_*, ...);
   whatever is then left for `analyst_iv` is refused by `check_imports.py`. The heavy file may also need an
   adaptation that no re-pointing gives (a name that slice 2's module lacks or defines differently): the task rows of
   (e) say which, and the check is the suite.""")

e("""python -m pytest -q                                     # whole suite; 1,188 passed at T17""",
"""python -m pytest -q                                     # whole suite; 1,188 passed at T17""")

e("""It reports a problem for
`import analyst_iv...`, a star import, a submodule imported as a name (`from analyst_iv import proposers`),
and any (module, name) outside the allowed list;""",
"""It reports a problem for
`import analyst_iv...`, a star import, a submodule imported as a name (`from analyst_iv import proposers`),
and any (module, name) outside the allowed list (dynamic imports through `importlib`, `__import__` or `exec`,
and relative imports, are out of scope: the reviewer ran each and the exit was 0; the tree has none except
`tests/case_data.py:78-79`, which loads slice 2's own case files) (lead);""")

e("""| T18 | `verify_evidence.py` (heavy 181): imports""",
"""| T18 | (lead, from review-imports 7) own `Sentence` has no `from_image`, `label`, `test` or `claim`: the heavy `verify_evidence._images` and the image rule are among the 8 dropped, so drop `_images`, adapt the `sentence()` helper of the tests to own `Sentence`, and cut the heavy test rows that need `tests.referee_runs`, `tests.clean_export`, `computed`, `referee_bridge` (the reviewer tried the plain re-pointing: 56 failed with `TypeError: Sentence.__init__() got an unexpected keyword argument 'from_image'`). `verify_evidence.py` (heavy 181): imports""")

e("""| T20 | `verify_claims.py` (heavy 800) imports `gates.{REASONS, TABLE_NOT_SHOWN, Gates, shown_codes, table_not_shown}`. Slice 2's `gates.py` has `Gates` (`gates.py:278`) and `TABLE_NOT_SHOWN` (`:128`) only; the other three are heavy-only: do not import them (the old notes already replace them).""",
"""| T20 | `verify_claims.py` (heavy 800) imports `gates.{REASONS, TABLE_NOT_SHOWN, Gates, shown_codes, table_not_shown}`. Slice 2's `gates.py` has `Gates` (`gates.py:278`) and `TABLE_NOT_SHOWN` (`:128`) only, **and own `TABLE_NOT_SHOWN` is not the heavy one** (lead, review-imports 1: heavy `gates.py:76` is a sentence, `verify_claims.py:615` prints `f". {TABLE_NOT_SHOWN}"`; own `gates.py:128` is a `Mapping[BlockerCode, tuple[str, str]]` read at `gates.py:420` as `text, clearing = TABLE_NOT_SHOWN[code]`, so a literal port prints a dict). The other three (`REASONS` at heavy `:127`, `shown_codes` `:319`, `table_not_shown` `:312`) are heavy-only and **no note of `final.json` replaces them**: the T20 writer says in the section what `_why` and `_left_out` use instead, derived from own `gates.py`, and lists the heavy test rows that need heavy `Gates` (`GateVerdict`, `SHIP_BLOCKERS`, `CAUSAL_BLOCKERS`, `ACTIONS`) or `CAUSAL_WORDS`, `SHIP_WORDS`, `ship_wording`, `wording_faults`, with what each becomes or that it goes.""")

e("""`replay_origin="hand-written"` stays a field of the report that `diagnose` sets when `--replay` is given (main's file format has no origin field).""",
"""`replay_origin="hand-written"` stays a field of the report that `diagnose` sets when `--replay` is given (main's file format has no origin field; (lead) the label is therefore an assertion of the CLI, not a fact the file carries: a replay recorded from a live run would be labelled hand-written too; h-16). One extra row (lead, from review-designs G5): a replay file's top-level keys are a subset of `{"mapping", "draft"}`, because `ReplayProposer` accepts any key and a misspelt stage fails only when that stage is asked for. The test-side heavy imports that (e) does not list for T25 are listed in review-imports "missing": `tests.referee_runs`, `tests.clean_export`, `tests.test_draft.renamed`, `report.Readout`, `computed`, `referee_bridge`, `readers.csv`, `gates.compute_gates`, `Feedback`, `ProposerResponse`; each heavy test row that needs one is cut or adapted (the T25 writer lists them).""")

e("""The structural bound is at most 6 requests per run (premise: 1 request and at most 2 repairs; draft: 1 and at most 2; each answer at most `MAX_OUTPUT_TOKENS = 32_000` tokens, `proposers.py:15`).""",
"""The structural bound is at most 6 calls of `propose()` per run (premise: 1 call and at most 2 repairs; draft: 1 and at most 2; each answer at most `MAX_OUTPUT_TOKENS = 32_000` tokens, `proposers.py:15`). (lead, review-designs W3) It is a bound on calls, not on HTTP requests: the SDK's default of 2 retries (`anthropic/_constants.py:11`) lets one call send up to 3 attempts, and the server-side fallback beta can re-run one. The provider console limit is the only ceiling on cost.""")

e("""| 12 | Whether main's `ReplayProposer` and `Request` stay as they are:""",
"""| 13 | (lead, review-designs W2) The loss of the fact-count refusal: a text brief of 400,000 one-letter paragraphs (1.2 MB) reads in 1.2 s and builds a ledger of 250 MB peak, 19 M characters of rendered ledger, before `LEDGER_CHARACTERS = 400_000` is tested; the door cap is 20 MB per file, so about 6.6 M facts fit. No wrong answer; a long wait and a big allocation for an absurd brief. | Not retired; listed in the T37 README limits. One constant and one test in `inputs.py` would retire it. |
| 14 | (lead, review-designs G1) A transport error in the middle of a stream (`httpx.ReadError`) escapes `AnthropicProposer.propose` as itself, so `cli.py` reports exit 3 ("a bug") instead of 4. Not tested against a real connection. | T38. |
| 15 | (lead, review-designs G3) Dead vocabulary is kept whole: `vocab.Trust` holds `read-from-image`, `InputRecord.kind` includes `image`, `QuestionKind` has `image_only`, `Problem.code` lists IMAGE, and `tests/test_ledger.py` uses them (lines 117, 146, 179). Whether T18 to T24 read them after their trims was not checked. | The T18 to T24 writers: each cut that nothing reads, with the suite as evidence. |
| 16 | (lead, review-designs G2) `replay_origin="hand-written"` is asserted by the CLI for every `--replay`, since main's file has no origin field. | Not retired. |
| 17 | (lead, review-designs G4) `Ledger` is documented immutable but `ledger.entries = ()` is assignable (inherited from the heavy file; nothing assigns it). | Not retired. |
| 18 | (lead, review-imports 4) After the replay nothing in the delivered repository enforces the 9-name list of names: `test_independence.py` keeps the guard on submodules, `check_imports.py` lives in the plan's tools. | Not retired (one line in the T37 README). |
| 19 | (lead, review-designs G6, G7) The origin headers are checked by tools that are not in the delivered repository; the `__version__` import and the report line `Analyst's IV <version>` are an extra that nothing would miss (RULES a1). Candidates for a cut under CLAUDE.md; kept because T09's tests pin the line and a JSON key. | The owner may cut: one import, one line, one key. |
| 12 | Whether main's `ReplayProposer` and `Request` stay as they are:""")

for old, new in edits:
    n = text.count(old)
    if n != 1:
        sys.exit(f"errata: {n} occurrences of {old[:70]!r}")
    text = text.replace(old, new)
path.write_text(text)
print("applied", len(edits))
