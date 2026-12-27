# Review of the re-base rules, lens: designs (ledger and model layer)

Reviewer: subagent, read-only on the sandbox, the heavy tree and main. Everything below was run or
read now, unless a line says "not checked". Paths are under
`/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/`
(written `P/`). My experiments live in `P/rebase/tmp-review/` (`tree/` = copy of the reference tree,
`treeB/` = the same with option B's ledger files swapped in, `exp/e1..e7`).

Python for every run: `P/baseline2/venv/bin/python` (3.12, pytest 8.4.2, anthropic 1.17.0, defusedxml
present, no python-docx, no lxml).

## Summary

The ledger design (option A) and the model-layer design (own repair loop over main's `Proposer`) both
work as the rules say. Prototype results:

- 1,188 tests pass on a copy of the reference tree, as stated.
- The ledger is immutable in practice, ids are stable through `withhold` then `extended`, and the report
  JSON of a ledger has the 9 keys the contract names.
- A replayed repair round through main's real `ReplayProposer` works for both stages and keeps an image
  block.
- 29 of 29 hand mutants of the owned `ledger.py` are killed by `tests/test_ledger.py` alone.

Four claims are wrong or overstated, and five gaps are not in the rules (listed below). The most
important:

1. RULES b1 says that if the owner picks option B "exactly four things change". It is false. Swapping
   B's files into the tree breaks 4 tests in two other test files and removes two names that T18
   imports.
2. RULES a2 calls the dropped `MAX_FACTS` and the reader caps harmless on the strength of a name grep.
   The heavy reader refused more than 3,000 facts at read time. Now a brief of 1.2 MB builds a
   250 MB, 19-million-character ledger before the only remaining bound (400,000 characters) is
   looked at. RULES (h) does not list this loss.
3. "At most 6 requests per run" (RULES e T38, b2, REV8 item for design row 8) holds for calls of
   `propose()`, not for HTTP requests.
4. The rules carry the owner's decision "its ledger and its proposers" as if option A carried it out.
   Option A uses none of main's ledger. The architect did flag it as an owner question, but the text
   of RULES and REV8 items 5, 7 and 8 is written as decided.

## 1. Claims checked

### 1.1 Held

| Claim | Evidence |
|---|---|
| The 9 imported names and their "defined at" lines (RULES a1, `proposers.py` 13, 15, 20, 25, 33, 38, 42, 46, 54, 83; `__init__.py:3`) | Read main's `proposers.py` (137 lines) and `__init__.py`; every line number matches. `check_imports.py` on my tree copy: 8 import lines, 0 problems, exit 0. |
| 619 source lines, 616 test lines, 8 owned modules; collected tests ledger 7, reader_text 6, reader_docx 15, fence 6, repair 11, independence 27 | `wc -l` of the 8 modules gives 19+24+167+74+86+50+56+143 = 619; of the 6 test files 185+78+97+92+143+21 = 616; `pytest --collect-only -q` per file gives the counts. |
| Whole suite: 1,188 passed | `PYTHONPATH=src pytest -q -p no:cacheprovider` in `tmp-review/tree`: "1188 passed in 35.17s". |
| `check_headers.py` accepts the owned pairs | Ran it on ledger, repair, fence, problems, vocab, errors, readers/text: "0 problems" each. |
| REV8 applies cleanly to the committed design and contract | `exp/e6_rev8.py`: 48 items, every "Now" text occurs exactly once on its stated line, 0 problems. `exp/e7_apply_rev8.py` applied all 48 to scratch copies; grep of the applied design for `ProposerResponse`, `ReplayCall`, `from_files`, `slice 1's Entry`: no hit. The one phrase that stays stale is design line 159 ("written by hand and labelled so"), see G2. Whether the replaced sentences read well in context is not checked. |
| Ids are stable and growth is immutable (the `diagnose.py` sequence `withhold` then `extended(gate_facts)`) | `exp/e1_ledger.py`: ids E1..E6 through `build_ledger`, `extended`, `withhold(["E2","E5"])`, `extended(gate fact)`. The earlier ledger objects are unchanged; a withheld entry stays withheld after a later `extended`; `withhold` twice, `withhold([])`, `extended([])` are idempotent; an unknown id gives `ValueError`; out-of-order entries refused. |
| Report JSON of a ledger | `to_json` keys, in order: `id label text value unit file location trust withheld` (9). `json.dumps(allow_nan=False)` passes. A hand-built `Entry` holding NaN reaches `to_json` and is then refused by `allow_nan=False`. A lone surrogate cannot be written with `ensure_ascii=False`, and `report.render_json` already handles it with `backslashreplace` (reference `report.py`). |
| Premise repair through main's real `ReplayProposer` | `exp/e2_model.py`: `run_premise` with a spy around `ReplayProposer({"mapping":[bad, good], "draft":[...]})`: 2 calls, both `stage="mapping"`; blocks per request `[1, 2]`; the second request's last block starts "Your previous answer was checked..."; the previous answer is fenced; system and schema identical; models `['replay','replay']`; `feedback_sent == ("[SCHEMA] answer: missing key 'cause_quote'",)`; the "draft" answers are not consumed. |
| Draft repair through the same loop | Same file: `run_with_repairs` with `stage="draft"`: 2 calls, `log.stage == "draft"`. Note the shipped `test_repair.py` never uses `stage="draft"` (see section 3). |
| An image block survives a repair round | Request content types are `['text','image','text']`: the same image object, the feedback after it. `AnthropicProposer.request_body` gives a JSON-serialisable body with `max_tokens` 32000 and the beta list. |
| Moving the feedback append into `repair.py` keeps what the model sees | Heavy `AnthropicProposer.request_body` also appended the feedback as the last text block of the same user turn (read, heavy `proposers.py`). |
| The owned `ledger.py` is guarded by its tests | `exp/e5_mutate_ledger.py`: 29 hand mutants of `ledger.py` (withhold variants, `extended` in place or from 0 or dropping old entries, constructor order, `get`, render line-break and label rules, trust/unit/NaN validation, `ENTRY_ID`, `is_entry_id`, `to_json` dropping `withheld`) run against `tests/test_ledger.py` alone: 29 killed of 29. |
| The dropped `place`, `short_label`, `sentences`, `MAX_FACTS` are not named by the heavy sources of T18 to T25 | `grep -n "place(\|sentences(\|short_label(" ` over heavy `verify_evidence, verify_claims, verify_figures, verify, draft, gates, quotes, figures`: no hit. The names are used by heavy `report.py`, `counts.py`, `mapping.py`, `readers/csv.py`, `readers/docx.py` and `inputs.py`, none of which T18 to T25 adapt whole (slice 2 has its own `report.py`, `premise.py`, `header.py`). |
| `import analyst_iv.proposers` pulls defusedxml (so slice 2 needs it installed) | Read `proposers.py` (imports `analyst_iv.documents`, which imports defusedxml); main's `pyproject` lists `defusedxml>=0.7,<1`. |

### 1.2 Wrong

**W1. RULES b1: "If the owner picks B, exactly four things change, and nothing else ... the 18 sections
do not change" (RULES.md:144 to 148).**

I built `tmp-review/treeB` (reference tree plus `P/rebase/tmp-ledger/final/{ledger,vocab,test_ledger}.py`)
and ran the whole suite: 4 failed, 1,189 passed (total 1,193 = 1,188 minus 7 plus 12).

- `tests/test_diagnose.py:97`, `:101` and `tests/test_inputs.py:324`, `:358` read `ledger.entries`.
  B's `Ledger` has no `entries` (`AttributeError ... Did you mean: '_entries'?`).
- B's `ledger.py` has neither `ENTRY_ID` nor `is_entry_id`. RULES (e) T18 says `verify_evidence`
  imports both from `analyst_iv_diagnose.ledger`, so the 18 sections do change (T18 at least).
- B's test file has 12 tests, so the counts of RULES 0.2 and the 1,188 total change too; that one is
  stated ("12 tests") but not carried into the "nothing else" sentence.
- RULES 0.1 row 1 ("exactly 9 names") and the (e) T37 README row (imported-names list) change.
- The pointer "REV8 item 4" is the wrong item: item 4 is the contract status line (`REV8.md:69`). The
  items that say the ledger is the package's own or list the imported names are 5, 7, 8, 16, 34, 43.

Fix: replace the sentence by "five things change and the tree needs two additions to B" or, better,
re-state B as: B's `Ledger` keeps a public `entries` tuple property, and B's `ledger.py` keeps `ENTRY_ID`
and `is_entry_id`; then re-run the suite on a swapped tree and quote the number.

**W2. RULES a2: the `MAX_FACTS` and reader-cap trims are "missed by nothing" (RULES.md:112 to 114,
and b3).**

The evidence given is a name grep of T18 to T25. A grep of names cannot show that a limit is not
missed: the limit was a behaviour. Heavy `readers/text.py:85` and `readers/docx.py:629` refused a file
with more than 3,000 facts at read time; `_MAX_RUNS`, `_MAX_BLOCKS`, `_MAX_CELLS` did the same for Word.
Old heavy reader, run now (`work/oldcheck`): `read_text` on 3,001 paragraphs raised `InputError ...
holds more than 3,000 facts; the limit is 3,000`.

Measured now on the new design (`exp/e4_crowd.py`, a text brief of one-letter paragraphs):

| paragraphs | file | read | ledger | `render` output | peak RSS |
|---|---|---|---|---|---|
| 100,000 | 0.3 MB | 0.2 s | 0.4 s | 4.58 M characters | 71 MB |
| 400,000 | 1.2 MB | 1.2 s | 1.8 s | 18.98 M characters | 250 MB |

The only remaining bound is `LEDGER_CHARACTERS = 400_000` (`diagnose.py:159` to `161` in the reference
tree), tested after the read and the computation. The door cap is 20 MB per file (`inputs.py`
`_LIMITS`), so about 6.6 M facts fit through. Not an exploit, no wrong answer, but a 20 MB brief is a
long wait and a big allocation, and the heavy tree refused it in a line. RULES (h) lists text boxes and
similar losses but not this one; `needs.md` did note it.

Fix: either keep a fact count refusal in `inputs.py` (one constant and one test, the pattern the heavy
tree had) or add the loss to (h) with the numbers above and decide it with the owner. The cheapest
honest cut under CLAUDE.md is to list it in (h), because nothing breaks for a normal brief.

**W3. "At most 6 requests per run by construction" (RULES.md:420 e T38; REV8.md:467; b2).**

True of calls to `propose()` (premise 1 + 2 repairs, draft 1 + 2 repairs). Not of HTTP requests: main's
`AnthropicProposer` makes the client with `anthropic.Anthropic()` and the SDK default
`DEFAULT_MAX_RETRIES = 2` (`anthropic/_constants.py:11`), so one `propose()` can send up to 3 HTTP
attempts, and `fallbacks="default"` with the beta `server-side-fallback-2026-07-01` can have the server
re-run a request. A run is bounded by 6 calls, not by 6 requests or by a cost. Not tested against the
real API.

Fix: write "at most 6 calls of `propose()` (each may be retried by the SDK); the cost is bounded by the
provider console limit", and keep the console limit as the real ceiling (it already is).

**W4. RULES 0.1 / REV8 items 5, 7, 8 against the owner's decision text.**

The owner's text: slice 2 "uses main's slice 1 (its ledger and its proposers)". Option A imports
nothing from `analyst_iv.ledger` (the import table has only `__version__` and `proposers`). The rules
say this honestly in b1 and list it as an owner question, but REV8 item 5 states "the ledger, the Word
reader and the repair loop are this package's own" as settled, and the delivered design and contract
would carry it. If the owner reads "its ledger" literally, REV8 items 5, 7, 8, 16, 34, 43 and the whole
of a1 are wrong as issued.

My opinion under CLAUDE.md: A is the better design (nothing in slice 2 consumes main's `Entry`; the
check `check_imports` shows no slice 2 code hands its ledger to main's code, and B would add a
subclass, a private `_entries` reach and two row shapes for no consumer). But it is a departure from
the literal text, so it should be the first owner question, not a footnote, and REV8 should not be
applied until it is answered, or the rules should say they are written for A pending the answer in the
rule text itself, not only in b1.

### 1.3 Held with a note

- "Nothing in slice 1 on main may be edited": held. `check_imports` reads main's source and imports
  only the 9 names; I ran no git there and changed nothing.
- REV8 item 8 (the model-layer paragraph, design line 139) says "no usage"; correct: main's `Response`
  has `text` and `model` only (`proposers.py:33`).
- Design line 159 still says "Replays written by hand and labelled so"; see gap G2.

## 2. What the rules do not cover (gaps)

**G1. Transport errors in the middle of a stream escape raw (proposer.md R3; confirmed).**
`AnthropicProposer.propose` catches only `TypeError`, `AuthenticationError`, `APIStatusError` and
`APIConnectionError`. `exp/e3_live.py` (fake client whose `get_final_message()` raises `httpx2.ReadError`)
shows the error escapes as itself, not as `ProposerError`. Reading `anthropic/_streaming.py:71`: the
stream iterates `iter_bytes()` unwrapped. `cli.py` maps an unknown exception to `EXIT_INTERNAL` (3, "a
bug") instead of `EXIT_MODEL` (4). In T38, a dropped connection would report a bug. Not tested against a
real connection. Fix: one `except Exception` is not wanted (it would hide bugs); instead a narrow
`except (httpx.HTTPError, OSError)` around the call in `run_with_repairs`' caller in `diagnose.py`
mapping to `ProposerError`, with one test, or list it in (h).

**G2. A replay's origin is asserted by the CLI, not carried by the file.** Main's `from_file` accepts
only an object of lists. The rules have `diagnose` set `replay_origin="hand-written"` for every
`ReplayProposer`. A replay recorded from a live run (proposer.md exp_record shows it is mechanical)
would be labelled hand-written in the report. Design line 159 says "written by hand and labelled so";
the label is now true by assertion only. Fix: word the label "replay (origin not recorded)", or say in
(h) that the label is an assertion.

**G3. Dead vocabulary is kept whole.** `vocab.Trust` still holds "read-from-image"; `InputRecord.kind`
includes "image" while `inputs.py:56` has `Kind = Literal["csv","docx","text"]`; `QuestionKind` keeps
"image_only"; `Problem.code` comment lists "IMAGE". `tests/test_ledger.py` uses `read-from-image`,
`dashboard.png`, "Referee statistics (counts)" and a comment about "V3 and V4" (lines 117, 146, 179).
The design and contract never mention them (design line 44 says V3 images was removed from
`verify_evidence`). Some of it may be read by T18 to T24 (heavy `draft.py:103,287,307`,
`verify_evidence.py:137`), so I did not mark it removable, but the rules should say which uses remain
and cut the rest, because CLAUDE.md asks what would break without each. Not checked: whether any
T18 to T24 file reads `read-from-image` after its REV8 trims.

**G4. `Ledger` is documented immutable and is not.** `ledger.entries = ()` is assignable and leaves
`_by_id` stale (len 0, `get("E1")` still found); `["E1"] in ledger` raises TypeError (unhashable). A
frozen dataclass or `__slots__` and `__setattr__` would close it. Inherited from the heavy file, so not a
regression, and nothing in slice 2 assigns it. Worth one line in (h) or one `frozen=True`.

**G5. `ReplayProposer` is lenient in ways the replayable tests depend on.** It silently accepts an
unknown stage key (a replay file with `"premise"` instead of `"mapping"` is accepted at construction and
fails only when the stage is asked for), and surplus answers are never reported (proposer.md R6, R7). The
rules name the stage `mapping` for the premise, but no test checks a replay file for stage names. The
shipped `test_repair.py` uses `stage="mapping"` for every request, so the loop with `stage="draft"` is
never run there; only T25's tests will.

**G6. Plan-side tools are provenance prose for a reader who cannot run them.** 14 origin headers point
to "plan tree (commit d9a6907; not on main)" and are checked by `check_headers.py` and
`check_imports.py`, which need the heavy tree and live outside the delivered repo. After the commit
nothing re-runs them, and the hash itself is unchecked (RULES h-2). Under CLAUDE.md ("would anything
break or be missed without it?"): the headers are not missed by any test; they are required by REV8
item 13 as a replacement for the old copy-drift text. I would keep the header sentence (cheap) and say
so, but the delivered repo should not carry a gate that a reader cannot run.

**G7. `analyst_iv_version` and the `__version__` import are an extra that nothing would miss.** RULES a1
admits "the contract does not promise either" (RULES.md:66). It forces a package-root special case in
`check_imports` and in `test_independence`, a report line and a JSON key. The counter-argument (record
which slice 1 made the model calls) is real, but with replays it records nothing, and the version is not
changed by any edit of the proposer. Candidate cut: drop the import, the line and the key; the import
table becomes "8 names of one module".

## 3. Prototype log

| File | What it ran | Result |
|---|---|---|
| `tmp-review/exp/e1_ledger.py` | ledger growth, ids, JSON, surrogates | all cases as in 1.1 |
| `tmp-review/exp/e2_model.py` | repair through main's `ReplayProposer` (premise, draft, image) | as in 1.1 |
| `tmp-review/exp/e3_live.py` | fake client raising mid-stream | raw `ReadError`, not `ProposerError` (G1) |
| `tmp-review/exp/e4_crowd.py` | 100k and 400k paragraphs | table in W2 |
| `tmp-review/exp/e5_mutate_ledger.py` | 29 mutants of `ledger.py` | 29 killed of 29 |
| `tmp-review/exp/e6_rev8.py`, `e7_apply_rev8.py` | REV8 items against the committed design and contract | 48 items, 0 problems |
| `tmp-review/treeB` | B's three files swapped into the tree, full suite | 4 failed, 1,189 passed (W1) |

## 4. Not verified

- Any real model call, and `AnthropicProposer` against the live API; real SDK mid-stream errors.
- The light Word reader on files written by Word (no python-docx, no Word available).
- T18 to T38 (not built); whether T18 to T24 files, once adapted, still need `read-from-image`.
- Mutation of `repair.py` (proposer.md says 13 of 13 killed; not re-run).
- Type checking; the CI patch.
- Whether REV8's replaced sentences read correctly in context (only the "Now" anchors were checked).
