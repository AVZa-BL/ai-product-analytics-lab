"""Patch final.json and contract/CONTRACT.md for the nine defects of the design workflow's Verify phase.

usage (from plan2/): python3 work/patches/patch_verify_fixes.py [--write]

Without --write nothing is changed on disk (a dry run that checks every anchor). Every replacement
asserts that its anchor occurs exactly once. final.json keeps its exact form: json.dumps(indent=1,
ensure_ascii=False) with no final newline.
"""

import json
import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent.parent
FINAL = P2 / "final.json"
CONTRACT = P2 / "contract" / "CONTRACT.md"
BACKUP = P2 / "work" / "patches"
WRITE = "--write" in sys.argv[1:]

SRC = "analyst-iv-diagnose/src/analyst_iv_diagnose/"


def rep(text: str, old: str, new: str, *, where: str) -> str:
    n = text.count(old)
    assert n == 1, f"{where}: anchor found {n} times: {old[:90]!r}"
    return text.replace(old, new)


raw = FINAL.read_text(encoding="utf-8")
data = json.loads(raw)
assert json.dumps(data, indent=1, ensure_ascii=False) == raw, "final.json is not in its exact form"
T = {t["id"]: t for t in data["tasks"]}
log: list[str] = []


def note(tid: str, old: str, new: str) -> None:
    T[tid]["writer_notes"] = rep(T[tid]["writer_notes"], old, new, where=f"{tid}.writer_notes")
    log.append(f"{tid}.writer_notes")


def append_note(tid: str, text: str) -> None:
    assert text not in T[tid]["writer_notes"], f"{tid}: already patched"
    T[tid]["writer_notes"] = T[tid]["writer_notes"].rstrip() + " " + text
    log.append(f"{tid}.writer_notes (appended)")


# --- defect 1 (major): the premise step of prepare belongs to T17, the harness passes the brief ----
# (e) T10: prepare reads the brief role although the flag arrives with T25.
note(
    "T10",
    "Do not import figures or any step-4 module.",
    "`prepare` reads the role `brief` whenever the request has one: the door reads it (T02), so the "
    "brief's paragraphs (a Word brief's table cells too) are the first entries of the ledger from this "
    "task on, although the flag --brief is added by T25 (contract 1.2); `prepare` has no premise step "
    "here (its second parameter exists and is unused until T17 completes it). test_diagnose.py builds "
    "a request with the brief of set A and asserts that the brief's paragraphs are ledger entries, "
    "located `brief.md, paragraph N`. Do not import figures or any step-4 module.",
)

# (b) T17 completes prepare: edits diagnose.py, depends on T10.
t17 = T["T17"]
assert t17["modifies_existing"] == [SRC + "computed_table.py"], t17["modifies_existing"]
t17["modifies_existing"] = [SRC + "computed_table.py", SRC + "diagnose.py"]
assert t17["depends_on"] == ["T14", "T16"], t17["depends_on"]
t17["depends_on"] = ["T10", "T14", "T16"]
assert t17["est_source_lines"] == 300
t17["est_source_lines"] = 320
append_note(
    "T17",
    "diagnose.py (+20, an edit of T10's file): complete `prepare(request, premise: PremiseQuotes | None "
    "= None)`: with a premise, step 9 of contract 4.1 runs `premise.read_premise` on the accepted quotes "
    "into `Computed.premise` once the movement is computed, so that the ledger holds the premise "
    "entries and `Gates.premise_state` reads `read`; without a premise nothing changes. `run_diagnosis` "
    "is not touched here (T25 calls `run_premise`, then `prepare` a second time). Test it in "
    "test_premise.py: `prepare` on the file set of the case with a hand-built `PremiseQuotes` (the five "
    "quotes of the case's brief) gives the entries named in the assertions above.",
)

# (c) T25 loses that item.
t25 = T["T25"]
assert t25["depends_on"] == ["T10", "T18", "T19", "T20", "T21", "T22", "T23", "T24"], t25["depends_on"]
t25["depends_on"] = ["T10", "T17", "T18", "T19", "T20", "T21", "T22", "T23", "T24"]
assert t25["est_source_lines"] == 240
t25["est_source_lines"] = 220
note(
    "T25",
    "diagnose.py (+80): after prepare(): run_premise (replay task `map`), computed_table premise entries,",
    "diagnose.py (+60): after prepare(): run_premise (replay task `map`), then `prepare(request, quotes)` "
    "a second time (T17 completed prepare's premise step: the premise entries come from it, this task "
    "only calls it),",
)

# (d) T18: the harness always passes the brief and builds PremiseQuotes by hand.
note(
    "T18",
    "(3) fixture(name): the case ledger (cached once per process: diagnose.prepare on the file set of "
    "the case with a hand-built Premise) or a recipe. The request of the case is built from the roles "
    "of file set B (header, brief, breakdown, changelog, players, retention) that the command accepts: "
    "harness.case_request() keeps a role only when `cli.build_parser()` has the flag `--<role>` (look "
    "it up in the parser's option strings), so the case fixture grows with the pipeline as later tasks "
    "add flags and no later task edits the harness.",
    "(3) fixture(name): the case ledger (cached once per process: `diagnose.prepare(request, quotes)` on "
    "the file set of the case with a hand-built `PremiseQuotes`, the five quotes of the case's brief "
    "typed in the harness; T17 completed prepare's premise step) or a recipe. The request of the case is "
    "built from the roles of file set B (header, brief, breakdown, changelog, players, retention): "
    "harness.case_request() always passes header, brief and breakdown (the door reads the brief from T02 "
    "on, and the harness builds a `DiagnoseRequest`, not a command line, so the flag --brief that T25 "
    "adds is not needed) and keeps changelog, players and retention only when `cli.build_parser()` has "
    "the flag `--<role>` (look it up in the parser's option strings), so the case fixture grows with the "
    "pipeline as later tasks add flags and no later task edits the harness.",
)

# --- defect 3 (minor): the labels of the exhibit are the oracle's ---------------------------------
append_note(
    "T18",
    "The labels of the exhibit examples165.json (D13z, D17x and the like) are the oracle's, not the "
    "contract's row ids: find the contract row by its sentence. Ignore the exhibit's `step_guess` field "
    "(it is stale for #131 and #151): the task lists of this plan decide at which task a row passes.",
)

# --- defect 2 (minor): spec_refinements[0] -------------------------------------------------------
ref = data["spec_refinements"][0]
assert ref["spec_text"].startswith("Design section 12 (step 4 to step 7)"), ref["spec_text"]
ref["issue"] = rep(
    ref["issue"],
    "One sentence of the D17 row declares the event ev5 and a free-text action; it needs the change log "
    "and the gate, which exist only from step 5. The counted sentence of D2 that needs the players "
    "tie-out is in step 6.",
    "Two sentences move against the design's count of 66, 29, 5 and 65. Example #18 (label D2-count, the "
    "counted sentence of D2: '3 checks could not be run: ...') holds only when the players tie-out is "
    "checkable, so it passes at step 6, not step 4 (ground note H02). Example #151 (oracle label D17x, "
    "the last Fail of the `D16, free text` row: 'Pull iOS 3.4.' for the event ev5) needs the change log "
    "and the gate, which exist from step 5.",
    where="spec_refinements[0].issue",
)
ref["plan_wording"] = rep(
    ref["plan_wording"],
    "(65 at the cut line, 95 after step 5, 100 after step 6, 165 at the end).",
    "(65 at the cut line, 95 after step 5, 100 after step 6, 165 at the end): #18 passes at step 6 and "
    "#151 at step 5.",
    where="spec_refinements[0].plan_wording",
)
log.append("spec_refinements[0]")

# --- defect 4 (minor): T16 schemas.py copy has an empty diff -------------------------------------
k = [c for c in T["T16"]["copies"] if c["src"] == "analyst-iv/tests/schemas.py"]
assert len(k) == 1 and k[0]["kept"] == "KEYWORDS, FORBIDDEN_NAMES, the subset checker; diff about 9 lines"
k[0]["kept"] = "whole file, empty diff (byte-identical)"
log.append("T16.copies[schemas.py]")

# --- defect 5 (minor): T19 figures.py names and sizes --------------------------------------------
copies = {c["src"]: c for c in T["T19"]["copies"]}
c = copies["analyst-iv/src/analyst_iv/figures.py"]
assert c["kept"].startswith("94 definitions same, 3 adapted (_EXEMPT loses the 95% interval")
c["kept"] = (
    "94 definitions same, 3 adapted (`_EXEMPT`, `_PARTS`, `_SPELLED`), 1 new (`_COUNTED`); slice 1's file "
    "has 694 lines and the adapted one about 723; diff 68 lines; header 25 lines with 97 names (94 same, "
    "3 adapted)"
)
c = copies["analyst-iv/tests/test_figures.py"]
assert c["kept"] == "none hashed; diff 70 of 1,086 lines; 435 rows unchanged, 8 adapted"
c["kept"] = (
    "none hashed; slice 1's file has 1,080 lines and the adapted one about 1,086; diff 70 lines; 435 "
    "rows unchanged, 8 adapted"
)
c = copies["analyst-iv/tests/test_verify_figures.py"]
assert c["kept"] == "none hashed; diff 293 of 878 lines = 0.33"
c["kept"] = (
    "none hashed; slice 1's file has 1,079 lines and the adapted one about 878; diff 293 lines = 0.33 of "
    "the adapted file"
)
T["T19"]["risk_note"] = rep(
    T["T19"]["risk_note"],
    "figures.py is a `copy` block (diff 68 of 723 lines, header of 25 lines with 97 names), "
    "test_figures.py a `copy` block (diff 70 of 1,086), test_verify_figures.py a `copy` block "
    "(diff 293 of 878); verify_figures.py a file block.",
    "figures.py is a `copy` block (diff 68 lines on slice 1's 694, header of 25 lines with 97 names), "
    "test_figures.py a `copy` block (diff 70 lines on slice 1's 1,080), test_verify_figures.py a `copy` "
    "block (diff 293 lines on slice 1's 1,079); verify_figures.py a file block.",
    where="T19.risk_note",
)
note(
    "T19",
    "`copy` block against analyst_iv/figures.py (723 lines): 94 definitions same, 3 adapted: _EXEMPT "
    "loses the 95% interval, _PARTS becomes empty (no parts in the typed sentence), _SPELLED and "
    "_COUNTED carry the counted nouns of D2 (8 refused counts: arms, variants, groups, reviews, checks, "
    "rules, comparisons, sided; 21 nouns that make one or two a quantity in words).",
    "`copy` block against analyst_iv/figures.py (694 lines in slice 1, about 723 after the edits): 94 "
    "definitions same, 3 adapted, 1 new. Adapted: `_EXEMPT` loses two alternatives, the `95 % interval` "
    "one and the last one, the digit count of the parts of a test (`arms?|variants?|groups?|checks?|"
    "comparisons?|rules?` after a number, with its comment): 3 arms and 5 checks are figures now; "
    "`_PARTS` becomes the empty string (the eight nouns of D2, arms, variants, groups, reviews, checks, "
    "rules, comparisons and sided, no longer make a count a part of a test; keep the name and its two "
    "uses in `_SPELLED`); `_SPELLED` gains one alternative: `one` or `two` within two words before a "
    "counted noun of the ledger is a quantity in words (the 21 nouns of the D2 row of contract 8.2: "
    "check, event, segment, cohort, day, week, install, player, platform, source, change, look, "
    "dimension, metric, country, cell, age, step, cut, blocker, sentence; not `window`). New: "
    "`_COUNTED`, the pattern of those 21 nouns that the new alternative reads (define it just above "
    "`_SPELLED`).",
)

# --- defect 6 (minor): T02 counts the 22 definitions and names them ------------------------------
c = T["T02"]["copies"][0]
assert c["src"] == "analyst-iv/src/analyst_iv/readers/csv.py"
assert c["kept"].startswith("8 of 23 definitions kept unchanged (Table among them)")
c["kept"] = (
    "22 definitions in slice 1's file: 7 kept unchanged (`_MAX_PROBLEMS`, `_Rows`, `_DELIMITERS`, "
    "`_check_header`, `_check_widths`, `_refusal`, `_column_letters`), 2 adapted (`Table`: docstring only; "
    "`_filled_rows`: no per-player stop, no row cap), 13 dropped, plus 1 new (`read_table`); header names "
    "the slice 1 file and one hash per kept or adapted definition"
)
note(
    "T02",
    "readers/table.py: file block adapted from analyst_iv/readers/csv.py (257 lines). Keep the 8 "
    "definitions that carry no slice 1 reader (Table among them), add read_table(name, data) -> "
    "Table(file, header, rows): strict, dialect fixed, BOM refused or stripped as slice 1 does, ragged "
    "row, duplicate header, comma decimal, empty file and the per-file caps as slice 1. Raises "
    "analyst_iv.errors.InputError.",
    "readers/table.py: file block adapted from analyst_iv/readers/csv.py (257 lines, 22 top-level "
    "definitions). Kept byte for byte (7): `_MAX_PROBLEMS`, `_Rows`, `_DELIMITERS`, `_check_header`, "
    "`_check_widths`, `_refusal`, `_column_letters`. Adapted (2): `Table` (its docstring and the comment "
    "of `rows` are the stub's, the three fields are slice 1's) and `_filled_rows` (no per-player stop "
    "and no row cap: the early stop at MAX_TABLE_ROWS and the id-column test go; the strict csv.reader, "
    "clean_text, the spreadsheet row numbers and the `not readable as CSV` message stay). Dropped (13): "
    "`MAX_TABLE_ROWS`, `MAX_TABLE_COLUMNS`, `SAMPLE_ROWS`, `ID_COLUMNS`, `_NOT_COMPARED`, "
    "`_LISTED_COLUMNS`, `CsvRead`, `read_csv`, `_has_id_column`, `_check_size`, `_dataset`, "
    "`dataset_text`, `_cells`. New (1): `read_table(name, data) -> Table(file, header, rows)`: the flow "
    "of `read_csv` up to the width check, then every row; it refuses with the eight messages of "
    "contract 2.1 and no others (decoding through analyst_iv.readers.text.decode_text: a byte-order mark "
    "is dropped, a NUL refused). A comma decimal is not refused here (the typed breakdown reader refuses "
    "it, contract 2.2) and there is no cap on rows or columns (the door's size limit lives in inputs.py). "
    "Raises analyst_iv.errors.InputError.",
)
note(
    "T02",
    "all or nothing, caps, phases, a table READER_OF",
    "all or nothing, the caps (a CSV file over 20,000,000 bytes is refused with the message of contract "
    "2.1: slice 1's size limit is kept by the copy), phases, a table READER_OF",
)

# --- defect 7 (minor): T32 estimate ----------------------------------------------------------------
assert T["T32"]["est_source_lines"] == 100
T["T32"]["est_source_lines"] = 175
log.append("T32.est_source_lines")

# --- defect 8 (minor): the README states the decisions, T38 deletes the scaffolding ----------------
note(
    "T37",
    "Where it differs from the design).",
    "Decisions).",
)
append_note(
    "T37",
    "The section `Decisions` replaces a section that would point at the design: it is a table of the "
    "owner's decisions (decision, choice) written in the README's own words so that it stands alone when "
    "the design is deleted: scope and independence (three slices, each complete; the model drafts, code "
    "verifies; nothing imported from the lab's own package), files first and read-only SQL later, depth "
    "(where it moved, with a check against the usual range; why-candidates only as hypotheses with the "
    "check that would test them; no causal wording), metric kinds (additive, ratio and retention), size "
    "of version 1 (core, a change log and lifecycle accounting), a separate package that uses slice 1 as "
    "a library, reuse by copy with the diff stated, the model writes every section and code verifies it, "
    "recommendations only behind the gate (typed next checks and free-text actions checked by the gate, "
    "the cites, the frames and the word lists), one plan with a cut line, a strict file contract (long "
    "form CSV, ISO periods, a header block, no model mapping), the lifecycle basis (a day against the "
    "same weekday a week earlier, or weekly distinct players), the product-action gate kept as designed. "
    "No section number of the design appears in it, and no link to the design.",
)
append_note(
    "T38",
    "Closing step, after the README records the live run, in the same commit: delete the design, the "
    "contract and this plan, which are scaffolding (git keeps them), and drop ` (9.1)` from the two "
    "`gate.state` texts that print it, from the tests that pin them (T28, T35) and from nothing else "
    "(recorded assumption Q3). Example, from the repository root: `git rm -r "
    "analyst-iv-diagnose/docs/design analyst-iv-diagnose/docs/plans`, then the edit in gates.py or "
    "hypotheses.py and in the two tests, `python -m pytest -q` and `ruff check src tests` from "
    "analyst-iv-diagnose/ (both green), then `git commit -m 'analyst-iv-diagnose: record the live run; "
    "remove the design, the contract and the plan'`. Until that commit the three documents stay in the "
    "repository (recorded assumption Q1); committed code and README never cite them.",
)

# --- defect 9 (minor): T11 tolerance ---------------------------------------------------------------
note(
    "T11",
    "rate-standardised (average rates) 45.588 and 46.815;",
    "rate-standardised (average rates) 45.588 and 46.815 (exact values from the printed rates: "
    "45.5876 and 46.8145; the second is a tie at three decimals, so compare each value with the printed "
    "literal at a tolerance of 0.001 and never the text of a rounded float; where code prints a number "
    "its rounding is half up on `Decimal(repr(float(x)))`, contract 3.4);",
)

# --- user_decisions Q3 ---------------------------------------------------------------------------
ids = [q["id"] for q in data["user_decisions"]]
assert ids == ["Q1", "Q2"], ids
data["user_decisions"].append(
    {
        "id": "Q3",
        "question": "Should the two gate.state texts that print `(9.1)` keep that reference until the design is deleted?",
        "why_it_matters": "The committed contract writes `closed: the cause kind <k> has no product test (9.1)` and `closed: the campaign has no product test (9.1)` and pins them in its own gate lines; `(9.1)` is the design's section of the cause table, and a committed text may not cite a section number. Once the design is deleted the number points at nothing.",
        "options": [
            {
                "label": "Print both as the contract writes them, drop ` (9.1)` when the design is deleted",
                "consequence": "The two texts match the committed contract's own fixtures until the live run is recorded; the closing step of the live-run task removes the number from the two texts and from the tests of T28 and T35 in the commit that deletes the design (one edit in gates.py or hypotheses.py, one in each test).",
            },
            {
                "label": "Drop ` (9.1)` now",
                "consequence": "No committed text cites a design section at any time; the two texts and the tests that pin them differ from the committed contract's gate lines by those five characters, and the contract's own fixtures disagree with the code until the design is deleted.",
            },
        ],
        "recommended": "Print both as the contract writes them, drop ` (9.1)` when the design is deleted",
        "reason": "The committed contract wins where a plan and it differ, and the change is one edit that the live-run task already makes in the commit that deletes the design.",
        "tasks_affected": ["T28", "T35", "T38"],
    }
)
log.append("user_decisions Q3")

# --- CONTRACT.md -------------------------------------------------------------------------------
text = CONTRACT.read_text(encoding="utf-8")
text = rep(
    text,
    "| `diagnose` (T10) | `premise` (T17) | T25 | `prepare(premise)` | none |",
    "| `diagnose` (T10) | `premise` (T17) | T17 | `prepare(premise)` | none |",
    where="CONTRACT 10.2",
)
text = rep(
    text,
    "| `diagnose` | 8 | T10 | T25, T27, T32, T34 |",
    "| `diagnose` | 8 | T10 | T17, T25, T27, T32, T34 |",
    where="CONTRACT module map",
)
text = rep(
    text,
    "65, 30, 5 and 65 (65 at the cut line, 95 after step 5, 100 after step 6, 165 at the end): one sentence "
    "of the D17 row declares ev5 and a free-text action, and needs the change log and the gate of step 5 |",
    "65, 30, 5 and 65 (65 at the cut line, 95 after step 5, 100 after step 6, 165 at the end): #18 (the "
    "counted sentence of D2) holds only when the players tie-out is checkable, so it passes at step 6; #151 "
    "(the last Fail of the `D16, free text` row, which declares ev5) needs the change log and the gate of "
    "step 5 |",
    where="CONTRACT 11.1 row 1",
)

for line in log:
    print("patched", line)
print("CONTRACT.md: 3 anchors patched")

if WRITE:
    BACKUP.mkdir(parents=True, exist_ok=True)
    shutil.copy(FINAL, BACKUP / "final.json.before-verify-fixes")
    shutil.copy(CONTRACT, BACKUP / "CONTRACT.md.before-verify-fixes")
    FINAL.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    CONTRACT.write_text(text, encoding="utf-8")
    print("written")
else:
    print("dry run: nothing written")
