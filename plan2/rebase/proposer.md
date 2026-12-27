# Re-base note: the model layer of slice 2 on main's `proposers`

Author: analyst "proposer". Scope: how premise and draft talk to a model, offline and live, on MAIN's
slice 1 (`base2/analyst-iv/src/analyst_iv/proposers.py`, 137 lines). Nothing in slice 1 is edited.
Every experiment lives in `.../plan2/rebase/tmp-proposer/` (paths below are relative to it).
"Not checked" means exactly that.

## 1. Result

| Question | Decision | Cost |
|---|---|---|
| Repair feedback (main's `Request` has no feedback field) | The repair loop builds a NEW `Request` per round: `dataclasses.replace(request, content=(*request.content, text_block(feedback_block(previous, lines))))`. `Proposer.propose(request)` is unchanged. This is the pattern main's own `draft.py` and `mapping.py` use (feedback appended as a text block). | 1 new module `repair.py`, 139 lines |
| Stage names | `"mapping"` for the premise, `"draft"` for the draft. Both are in main's `Literal["mapping","draft"]`: type-correct, no change in slice 1. | design/contract word "task `map`" becomes "stage `mapping`" |
| Replay format | Main's own: ONE JSON file `{"mapping": [...], "draft": [...]}`, items are objects (dumped) or raw strings (for malformed answers), served in order per stage. The heavy `format/origin/calls` wrapper, `from_files` and image digests are dropped. | "hand-written" label moves from the file to the test docstring, the README and the report text |
| Which request does an answer answer | Order per stage is enough. The heavy replay was also per-task in file order. A wrong order fails loudly (parse or check error), a short replay fails loudly (`the replay has no further 'draft' response`). | no unused-answer check (main has none) |
| Images | None. Slice 2 has no image task: `image_block`, `Document` and `image_sha256` are never used. | 0 |
| Live adapter in T38 | `AnthropicProposer(model=args.model)` imported from `analyst_iv.proposers`, no wrapper, no effort flag (default `"high"`). `--model` defaults to `DEFAULT_MODEL`. Key and SDK come from the environment through slice 1's `[llm]` extra. | `--model` flag only |
| Usage / token counts | Dropped from report and JSON: main's `Response` has `text` and `model` only. T38 reads cost from the provider console. | report -4 lines |
| New code slice 2 owns | `repair.py` (139 lines) + `tests/test_repair.py` (117 lines). Nothing else in the model layer. | 256 lines |

Imported from main (8 names): `AnthropicProposer, DEFAULT_MODEL, Proposer, ProposerError, ReplayProposer, Request, Response, text_block`.

## 2. What main has and what slice 2 needs

| Need | Main (`proposers.py` line) | Heavy slice 1 (old plan) | Slice 2 on main |
|---|---|---|---|
| Request | `Request(stage, system, content, schema)` l.25-30, frozen | `Request(task, system, content, schema, max_tokens, image_sha256)` | `stage`; `max_tokens` is the global `MAX_OUTPUT_TOKENS=32_000` (l.15) |
| Feedback | none; `request_body` ignores `stage` (l.95) | `propose(request, feedback)`; adapter appended the feedback block | loop appends the block to `content` (repair.py `_with_feedback`) |
| Response | `Response(text, model=None)` l.33 | `+ usage` | no usage |
| Replay | `ReplayProposer(dict[str, list])`, `.from_file(path)` l.54-80; model `"replay"` | `format/origin/calls`, `.from_files`, `.origin` | main's, as is |
| Live | `AnthropicProposer(*, model, effort, client)` l.83-; maps missing credentials to `ProposerError` l.124 | same idea, `DEFAULT_EFFORT` | main's, as is |
| Repair loop, `AnswerError`, `Attempt`, `AttemptLog`, `DEFAULT_MAX_REPAIRS` | not in main (no `repair`, `fence`, `problems`, `readers` modules; main's own loops are inlined in `draft.py` and `mapping.py`) | `repair.py` 144 lines | NEW `repair.py` (below) |

## 3. Decisions

### D1. Repair feedback

- Prompt is the one the heavy adapter built (`feedback_block(previous_text, lines)` of `fence.py`, appended as the LAST text block). The model sees the same text as before.
- The replay never used feedback (it served the next answer in order), so no test of the old suite changes meaning.
- One test guards that feedback reaches the request (spy proposer, `test_a_repair_asks_the_same_request_plus_the_answer_and_its_problems`).
- Evidence: `exp_runtime.py` (d): a repair request has blocks `['text','text']`, the last starts `Your previous answer was checked and has problems...`, schema unchanged.

### D2. Stage names

- Runtime accepts any string: `ReplayProposer` indexes by `request.stage` (l.75-78) and `request_body` ignores `stage` (`exp_runtime.py` (a), (b)).
- A type check does not: `typecheck_stage.py` run with pyright and mypy (both installed here) flags `stage="premise"` and `stage="map"` (`Literal['mapping','draft']`), accepts `"mapping"` and `"draft"`. ruff (E,F,I,B,UP) passes all four.
- Neither pyright nor mypy is configured in main's CI or pyproject (grep found none), and main's four `test_proposers.py` tests do not check the Literal. So a private name would pass CI today and fail the first time someone adds a type check.
- Choice: use main's two names. Premise is "mapping" in main's sense (the model reads the brief and returns quotes the code checks). Cost: replay files key the premise under `"mapping"`; the `Request(...)` site in `premise.py` gets one comment line; log messages say "mapping answer" for the premise (a small wart, see risks).

### D3. Replay format and the mapping of hand-written replays

| Heavy | Main | What slice 2 does |
|---|---|---|
| `{"format":"analyst-iv-replay/1","origin":"hand-written","calls":[{"task","answer","image_sha256"}]}` | `{"mapping":[...],"draft":[...]}` | `from_file` refuses the heavy file ("an object of lists", `exp_runtime.py` (f)); slice 2's replays are written in main's format from the start (none exist yet: `clean.json`, `blockers.json` T25, `retention.json` T36) |
| `task` `"map"` | key `"mapping"` | |
| `answer` object or string | list item: object (dumped) or string (verbatim) | malformed answers stay writable as raw strings (`exp_runtime.py` (e): `"not json"` is served as is) |
| `origin: "hand-written"` | no label in the file; a string `origin` key is REFUSED by `from_file` (`exp_runtime.py` (f)) | `diagnose.py` sets `replay_origin="hand-written" if isinstance(proposer, ReplayProposer) else None`; honest because nothing in the tool records live answers |
| `from_files(a, b)` | `from_file(path)`, one file | `--replay FILE` takes one file; each replay file holds both stages |
| `image_sha256` per call | none | not needed (D4) |

- Order is enough: premise runs once, then the draft; the old `test_premise.py` passes with `ReplayProposer({"mapping": list(texts)})` and the mechanical edits of section 5 (whole suite: experiment 7).
- A missing stage is loud: `ProposerError: the replay has no further 'mapping' response` (`exp_runtime.py` (g)). So a typo in a replay key needs no extra test.
- A recorded live run turns into a replay mechanically: `exp_record.py` takes the `attempts` of a `diagnosis.json` (stage, answer in order) and builds the file; replaying it returns the answers byte for byte (printed `True`).
- Edge, not guarded: `from_file` lets a 5,000-digit number raise a raw `ValueError` and 100,000 nested brackets a raw `RecursionError` (`exp_edge.py`); other bad files give `ProposerError`. Replays are hand-written, so no guard (see risks).

### D4. Images

- grep over the old sandbox src finds no image block or image task; the only hits are the "picture(s) not read" notes in `inputs.py:94,118-119`. Design line 49 ("images and the picture phase dropped") and the dashboard image out of scope already say so.
- Design line 137 ("its `Task` literal (image, map, draft) fits the two model tasks") is stale for `image`.
- So `Request` never carries an image and the replay needs no image digest. Counting pictures in a Word brief belongs to the readers note, not to this layer.

### D5. Live adapter and T38

- `AnthropicProposer(model=args.model)` is built in `cli.py` in the same place as `ReplayProposer.from_file`, before any expensive work; `ProposerError` is caught once and mapped to `EXIT_MODEL=4`, as today.
- No effort flag: main's default is `"high"`, the heavy `DEFAULT_EFFORT` was `"high"` too. No wrapper, no subclass, no attribute assigned on an `analyst_iv` module (design rule kept).
- A missing key is refused at the first `propose` with `ProposerError("no credentials found: run `ant auth login`, set ANTHROPIC_API_KEY, or use --replay")`. Checked with the real SDK (anthropic 1.17.0) with no credentials and sockets patched to fail: exit path is `ProposerError`, no network touched (`exp_live.py`). It also shows `client.beta.messages.stream(**body)` accepts main's keyword arguments at signature level.
- T38 stays manual and owner-supplied: key by environment, spend limit, stop value. The request ceiling is structural: at most 6 requests per run (premise 1 + 2 repairs, draft 1 + 2 repairs), each capped at 32,000 output tokens; input is bounded by `LEDGER_CHARACTERS=400_000` (`diagnose.py:44`). The record of the run (model, answer, problems, feedback sent, repair rounds) comes from `diagnosis.json` attempts. Cost is read from the provider console.
- Install line stays `uv pip install -e "../analyst-iv[llm]" -e '.[dev]'` (main `pyproject.toml` extras `llm=["anthropic>=1.12,<2"]`).
- The recorded `model` is the REQUESTED model; a server-side fallback is invisible (`Response(text, model=self.model)`).
- Not checked: any real API call; that the server accepts `betas=["server-side-fallback-2026-07-01"]` + `fallbacks="default"` + `output_config` together. Main's README line 7 and design "Slice 1 is not proven live" say the same; T38 is the first proof, for both slices.

### D6. Usage dropped

- Old `report.py` used `a.response.usage` in `_attempt_line` and `_attempts_json` (key `"usage"`). Main's `Response` has none, so the "(N in, M out)" text and the JSON key go.
- Alternative not taken: a usage-recording `client` injected into `AnthropicProposer` (about 25 source + 15 test lines). Nothing breaks without it: T38 needs one number (cost of one run), and the console gives it.

## 4. New code slice 2 owns: `src/analyst_iv_diagnose/repair.py`

Tested file: `s2/analyst_iv_diagnose/repair.py`, 139 lines, sha256 `15eac55a...96d9` (full: `15eac55ae24dda44b2fe513c4be1e8db2b5f6fb8e4c116a89dc4f4b5b22e96d9`). The plan quotes it whole (the replay base has no heavy tree, so there is no `# copy:` header).

```python
DEFAULT_MAX_REPAIRS = 2          # "at most 2 repairs" = 3 calls
MAX_FEEDBACK_LINES = 40

class AnswerError(ValueError):                       # .violations: tuple[str, ...]
    def __init__(self, violations: Sequence[str]) -> None: ...

@dataclass(frozen=True, kw_only=True)
class Attempt:        number: int; response: Response; problems: tuple[Problem, ...]; feedback_sent: tuple[str, ...]
@dataclass(frozen=True, kw_only=True)
class AttemptLog:     stage: str; attempts: tuple[Attempt, ...]
@dataclass(frozen=True, kw_only=True)
class RepairResult[T]: parsed: T; problems: tuple[Problem, ...]; log: AttemptLog

def _with_feedback(request: Request, previous_text: str, lines: Sequence[str]) -> Request: ...
def run_with_repairs[T](request: Request, proposer: Proposer, *, parse: Callable[[str], T],
                        check: Callable[[T], Sequence[Problem]], max_repairs: int = DEFAULT_MAX_REPAIRS,
                        on_attempt: Callable[[Attempt], None] | None = None) -> RepairResult[T]: ...
def _feedback_lines(problems: Sequence[Problem]) -> tuple[str, ...]: ...
```

- Differences from heavy `repair.py` (144 lines): `stage` for `task`; no `subject`; no `Feedback` type; `Attempt` has no `task` (the log holds the stage); the feedback block is appended to the request instead of passed to `propose`.
- Behaviour kept: at most 3 calls; each repair carries only the LAST answer; only `repairable` problems go back; cut at 40 lines plus `... and N more problems of the same kinds; fix the pattern, not just these`; a structure error on the last attempt raises `ProposerError("the model's <stage> answer still has the wrong structure after N attempt(s), so none of it was used: ...")`; a proposer failure in a repair round raises `ProposerError("repair round N failed after M completed attempt(s), whose results are discarded: ...")`; a bug in `parse` (any non-`AnswerError`) propagates.
- It needs two modules owned by other notes, with this contract: `fence.feedback_block(previous_text: str, lines: Sequence[str]) -> str` and `problems.Problem(code, where, message, repairable=True)` with `.line()` that joins whitespace (`[V2] S3: a number that no entry holds`). My experiments used the heavy `fence.py` (54 lines, whole) and a 13-line stand-in `Problem`.
- WHERE IT LANDS: `report.py` (T09) imports `Attempt, AttemptLog` (old `report.py:30`) and `cli.py` (T10) imports `DEFAULT_MAX_REPAIRS` (old `cli.py:24`). So `repair.py`, `fence.py` and `problems.py` must exist before T09, not at T17. Recommendation for the merging note: `repair.py` and its test land in T09's task (first importer); `fence.py` with it.

## 5. Changes per slice 2 file (measured by diff of the mechanical edits in `hybrid/old`)

Model-layer edits only. Import changes for `fence`, `problems`, `ledger`, `readers` belong to other notes.

| File | Symbols | Lines +/- |
|---|---|---|
| `src/.../repair.py` | NEW, all of section 4 | +139 |
| `src/.../premise.py` | `task="map"` -> `stage="mapping"`; import `AnswerError, Attempt, AttemptLog, run_with_repairs` from `analyst_iv_diagnose.repair` | +2/-2 |
| `src/.../draft.py` | `task="draft"` -> `stage="draft"`; `AnswerError` import | +2/-2 |
| `src/.../report.py` | imports; `_attempt_line` (no usage, `log.stage`); `_attempts_json` (`"stage"` for `"task"`, no `"usage"`, no `"subject"`) | +3/-7 |
| `src/.../cli.py` | `DEFAULT_MAX_REPAIRS` import | +1/-1 |
| `src/.../diagnose.py` | `Attempt` import | +1/-1 |
| `tests/test_premise.py` | `ReplayProposer({"mapping": list(texts)})`, `request.stage`, `log.stage`, imports | +6/-6 |
| `tests/test_report.py` | `attempt(text, number, *, problems, feedback)` builds `Response(text)`; `log(stage, *attempts)`; JSON key lists | +18/-25 |
| `tests/test_draft.py` | `request.stage`, import | +2/-2 |
| `tests/test_cli.py`, `test_diagnose.py`, `test_rank.py`, `test_gate_actions.py`, `test_ratio_pipeline.py` | import only | +1/-1 each (5 files) |
| `tests/test_independence.py` | `IMPORTED` shrinks to the modules main provides (`proposers`, `ledger`, plus what other notes keep) | not measured, other note |
| `tests/test_repair.py` | NEW | +117 |

Totals measured: source +9/-13 (plus the 139 new), tests +31/-38 over 8 files (plus the 117 new).

Planned for T25 and T36 (not built, estimates):

| File | Change | Lines |
|---|---|---|
| `verify.py` (adapted copy) | `run_draft` over `repair.run_with_repairs`; `Proposer` from main | inside T25's 220 |
| `diagnose.py` | premise then draft; `replay_origin="hand-written" if isinstance(proposer, ReplayProposer) else None` (no `.origin`, no CLI parameter) | +60 |
| `cli.py` | `--brief`; `--replay FILE`; `--model NAME` (default `analyst_iv.proposers.DEFAULT_MODEL`); `--no-model`; proposer built before the expensive work, `ProposerError` -> exit 4 | +30 |
| `tests/replays/clean.json`, `blockers.json` (T25), `retention.json` (T36) | main's format `{"mapping": [premise answer], "draft": [answer, ...]}` | data |
| `tests/test_cli.py` | one parametrized exit-4 test: no key; unreadable replay; replay too short; answer unusable after repairs | in T25's 750 |

Wording of design/contract rev 8 to change: design 37 (imported list: add `repair`, `fence`, `problems` as slice 2's own; `vocab`, `errors`, `readers.*` are other notes), 65 ("task `map`" -> stage `mapping`), 137 (`propose(request, feedback)` -> `propose(request)`; "Task literal (image, map, draft)" -> "Stage literal (mapping, draft)"), 162 (live run is T38).

## 6. Tests

`tests/test_repair.py`, 7 functions, 9 cases, 117 lines (sha256 `34811d89...c99f`). It uses main's REAL `ReplayProposer` behind a 6-line spy (`Recorder`, test-local, not production code).

| Test | Guards |
|---|---|
| a repair asks the same request plus the fenced previous answer and fenced problems | the feedback reaches the request; `feedback_sent`; `log.stage` |
| parametrized: no repair allowed / nothing the model can fix / nothing wrong -> exactly 1 call | when the loop stops asking |
| at most three calls; each repair carries only the last answer (content grows by exactly 1 block) | the cap and no accumulation |
| 41 problems go back as 40 lines plus the "... and 1 more problems" line | the cut |
| a malformed answer goes back with every violation; one that stays so raises `ProposerError` | structure errors are never used |
| a replay that runs out in a repair round says what was discarded | the discard message |
| a bug in the parser is not taken for a bad answer | only `AnswerError` is repaired |

Mutation check (hand-made, `mutate.py`): 13 of 13 killed: no feedback block; feedback accumulates; feedback from the first answer; one repair too few; one repair too many; unrepairable problem sent back; cap 41; `feedback_sent` lost; no discard message; structure error returned; bug taken for bad answer; first violation only; schema problem not repairable. Not checked: mutants beyond these 13 (no mutation tool was run on this file).

Cuts, each with what would break without it (CLAUDE.md):

| Cut | Why nothing breaks |
|---|---|
| `Feedback`, `ReplayCall`, replay `format/origin/calls`, `from_files`, image digest, `usage`, `subject`, `Request.max_tokens` | no slice 2 code or test reads them; main has none of them |
| heavy `tests/test_proposers.py` (558 lines) copied | slice 1 on main has its own 4 tests for its own module |
| a replay-key typo test | a missing stage already raises `no further '<stage>' response` (verified) |
| "unused replay answers" check | main has none; a replay that is too long hides nothing the report shows (not guarded) |
| `PREMISE_STAGE`/`DRAFT_STAGE`, `REPLAY_ORIGIN` constants | two literals at one `Request(...)` site each |
| a guard for transport errors mid-stream (about 12 lines + 1 test) | see risk R3; T38 shows whether it happens |
| heavy test of the fence text in `test_repair.py` | `fence` has its own test (other note) |

## 7. Experiments (all in `tmp-proposer/`, nothing outside `rebase/` touched)

| # | Command / file | Result |
|---|---|---|
| 1 | `imports_check.py`: block referee, numpy, scipy, yaml, anthropic, docx, lxml in `sys.modules`, then import `analyst_iv.proposers` | loads only `analyst_iv`, `analyst_iv.documents`, `analyst_iv.ledger`, `defusedxml`; no forbidden module. PASS |
| 2 | `typecheck_stage.py` under pyright and mypy; ruff E,F,I,B,UP | `"premise"` and `"map"` flagged; `"mapping"` and `"draft"` clean; ruff clean |
| 3 | `exp_runtime.py` (a)-(g) | any stage string runs; `request_body` identical for two stage names; default model `claude-opus-5-5`, effort `high`; repair request has 2 text blocks; replay with raw string served in order, model `"replay"`; heavy format and string `origin` refused; missing stage is loud |
| 4 | `exp_live.py` (no credentials, HOME empty, sockets and DNS patched to fail) | real SDK 1.17.0 gives `ProposerError("no credentials found: ...")`; a fake client raising `httpx2.ReadError` mid-stream escapes RAW (not `ProposerError`) |
| 5 | `pytest tests/test_repair.py` against main's real `ReplayProposer` | 9 passed (7 functions); ruff check and format clean |
| 6 | `mutate.py` | 13/13 killed |
| 7 | hybrid tree (old sandbox src and tests, main's `proposers.py` and `documents.py`, slice 2's `repair.py`, mechanical edits only), whole suite excluding `test_copy_drift.py` | 1,152 passed, 2 deselected (1,143 old + 9 new) in 38 s |
| 8 | ruff on the hybrid edits | the only findings are import order after the rename (13 fixable, I001) and 4 E501 in `tests/recipes.py` that exist in the old sandbox; the plan's blocks must be written in sorted order |
| 9 | `exp_record.py`: attempts of a `diagnosis.json` shape -> replay file -> `from_file` -> served | answers come back byte for byte (`True`) |
| 10 | `exp_edge.py`: 6 bad replay files | missing file, bad UTF-8, bad JSON, object of non-lists -> `ProposerError`; 5,000-digit number -> raw `ValueError`; 100,000 nested brackets -> raw `RecursionError` |

The hybrid tree used heavy `fence.py`, `problems.py`, `ledger`, `readers` (other notes' modules), so the premise and draft code against MAIN's ledger shape is NOT tested by this note. `test_copy_drift.py` fails in the hybrid because it hashes against the heavy tree (expected; another note reworks it).

## 8. Risks

| # | Risk | Effect | Mitigation |
|---|---|---|---|
| R1 | Main's live adapter is unproven live (README line 7; design "Slice 1 is not proven live") | T38 may meet a server refusal of the beta parameters | T38 is manual and records the outcome; not checked here |
| R2 | `Response.model` is the requested model | a server-side fallback is invisible in the record | T38 notes the model asked; console shows the served one |
| R3 | Transport errors mid-stream escape `AnthropicProposer.propose` raw (fake client; SDK source `_streaming.py:71` iterates `iter_bytes()` unwrapped; not tested on a real connection) | the CLI would exit 3 (internal error) instead of 4 | no guard now; if T38 meets it, add 12 lines + 1 test in `cli.py` catching the SDK's error class |
| R4 | No usage in `Response` | cost read by hand | T38 asks the owner for the console number |
| R5 | Replays cite ledger entry ids | they go stale if entry order changes | contract 3.3 pins the order; the replay test fails loudly |
| R6 | `ReplayProposer` does not flag unused answers | a replay with a stray extra answer passes | not guarded |
| R7 | Log and error text says "mapping answer" for the premise | one odd word in an exit-4 message | accept, or give `AttemptLog` a label later |
| R8 | Bad replay file with a huge number or deep nesting gives a raw error (exit 3) | only for hand-written files | none |
| R9 | Main's `conftest.py` has no network or credential guard (the heavy one did) | a test could reach the network | T00 must add one; not this note |
| R10 | Rev 8 text still says task `map`, image, `propose(request, feedback)`, usage | readers meet the old model | section 5 lists the lines |
| R11 | `repair.py` is needed at T09, earlier than T17 | build order | section 4 |

## 9. Open questions (owner only)

1. Premise stage name. Options: "mapping" (main's, type-correct) or "premise" (clearer, fails pyright and mypy, breaks main's `Literal`). Recommendation: "mapping".
2. Usage for T38 cost. Options: read the console, or inject a usage-recording client (about 40 lines). Recommendation: console.

## 10. Not checked

- Any real model call; server acceptance of `betas` + `fallbacks` + `output_config`.
- Real-SDK mid-stream transport errors (only a fake client and a source read).
- The re-base of `fence`, `problems`, `readers`, `ledger` and `test_independence` (other notes).
- Whether the draft code runs against main's `ledger.Entry` shape.
- `test_copy_drift` at replay.
