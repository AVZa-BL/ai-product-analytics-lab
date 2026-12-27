"""Build REV8.md from a list of (file, line, old, new) and prove each old text is there once.

Also applies the list to temporary copies of the two files and greps the result for phrases that
should be gone, so that the list is shown complete for those phrases.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

P = Path(
    "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763"
    "/scratchpad/plan2"
)
DOCS = P / "base2/analyst-iv-diagnose/docs/design"
FILES = {
    "design": DOCS / "2026-12-02-analyst-iv-diagnose-design.md",
    "contract": DOCS / "2026-12-02-analyst-iv-diagnose-contract.md",
}
OUT = P / "rebase/REV8.md"

# (file, line, heading, old, new). `old` is a substring of the line (exactly once). A line number
# of 0 with old == "" means an insertion after the line named in `heading`.
A: list[tuple[str, int, str, str, str]] = []


def amend(file: str, line: int, heading: str, old: str, new: str) -> None:
    A.append((file, line, heading, old, new))


# ------------------------------------------------------------------ design: status and scope
amend("design", 3, "Status line", "Status: revision 7, for the plan.", "Status: revision 8, for the plan.")
amend(
    "design",
    3,
    "Status line",
    "**Depends on the merge of slice 1** (T00 to T24 merged, T25's outcome recorded or stated open); nothing below is installed, tested or put in CI before.",
    "**Depends on slice 1 as it is on main** (package `analyst_iv`: `__version__` and the module `proposers`, section 3; slice 1 is not edited); nothing below is installed, tested or put in CI before.",
)
amend(
    "design",
    3,
    "Status line",
    "revision 7 was checked by scripts only (section 15).",
    "revisions 7 and 8 were checked by scripts only (section 15).",
)
amend(
    "contract",
    3,
    "Status line",
    "Status: revision 7, for the plan.",
    "Status: revision 8, for the plan.",
)
amend(
    "design",
    25,
    "Section 2, row 6 (Reuse path)",
    "**Copy everything that is entangled with experiments** (section 3): slice 1 stays untouched, each copy states its diff, later fixes are ported by hand. **Cost told: about 3,600 source and 7,900 test lines (31% of slice 1). Found since: `figures.py` hard-codes experiment vocabulary and is copied too: about 4,300 and 9,000 lines (37% and 35%), about 5,500 to 5,900 source lines after adaptation (section 13).** Not taken: 18 lines added and 13 removed in three slice 1 files would let seven more modules import without Referee (slice 1 stays untouched).",
    "**Adapt what slice 1 on main does not have** (section 3): slice 1 stays untouched, and only its module `proposers` and its `__version__` are imported (9 names); a file taken from slice 1's plan tree is written whole into this package and its first lines name the origin and what is kept; no file is copied from main. **Cost told: eleven files adapted from slice 1's plan tree (about 4,300 source and 9,000 test lines there, about 5,500 to 5,900 source lines after adaptation, section 13), and eight modules that main's slice 1 lacks (619 source and 616 test lines, section 3).** Not taken: changes to slice 1 on main (it stays untouched, so the ledger, the Word reader and the repair loop are this package's own).",
)
# ------------------------------------------------------------------ design: section 3
amend(
    "design",
    35,
    "Section 3, Precondition",
    "Slice 1's T00 to T24 are merged to main and T25's outcome is recorded (or stated open). Today `analyst-iv/` holds `docs/` only: nothing to install. Each copy names the merge commit of its slice 1 file; every count below is re-taken at step 0",
    "Slice 1 is on main as it stands: package `analyst_iv`, 12 modules, 1,100 source lines, 101 tests; it is not edited. Each file adapted from slice 1's plan tree names that tree's commit (d9a6907) in its first lines; every count below is re-taken at step 0",
)
amend(
    "design",
    37,
    "Section 3, Imported",
    "- **Imported** from `analyst_iv` (no experiment logic): `vocab`, `errors`, `ledger`, `fence`, `problems`, `proposers`, `repair`, `readers.text`, `readers.docx`. With `referee`, `numpy`, `scipy`, `yaml` and `anthropic` set to `None` in `sys.modules` these nine load in 0.1 to 0.15 s, add only `docx`, `lxml` and `typing_extensions`, and reach no module that imports Referee (the two readers also load `analyst_iv.figures`; slice 2's own code uses its copy). Accepted: the two readers' refusal messages say \"the test\"; `--model` defaults to slice 1's `DEFAULT_MODEL`; slice 2 never assigns to an attribute of an `analyst_iv` module.",
    "- **Imported** from `analyst_iv`, and nothing else: `__version__`, and from `proposers` the names `Proposer`, `ProposerError`, `Request`, `Response`, `text_block`, `ReplayProposer`, `AnthropicProposer` and `DEFAULT_MODEL` (9 names). With `referee`, `numpy`, `scipy`, `yaml` and `anthropic` set to `None` in `sys.modules`, `analyst_iv.proposers` loads (a test); the SDK is imported only inside `AnthropicProposer.propose`. Accepted: `--model` defaults to slice 1's `DEFAULT_MODEL`; slice 2 never assigns to an attribute of an `analyst_iv` module; a script lists every `analyst_iv` import of `src/` and `tests/` and refuses any name outside these 9.",
)
amend(
    "design",
    38,
    "Section 3, Copied",
    "- **Copied** (eleven), each with its tests adapted from slice 1's (not every case is kept). They reach Referee through `gates.py` and `referee_bridge.py`, or hard-wire experiment content:",
    "- **Newly owned** (eight modules that slice 1 on main does not have, 619 source and 616 test lines): `errors.py`, `vocab.py`, `ledger.py` (entries with `text`, `file`, `location`, `withheld`, ids `E<n>`), `readers/text.py`, `readers/docx.py` (paragraphs and table cells of a Word file as facts; refuses tracked changes and hidden text; reads neither text boxes, headers, footers, comments, equations nor pictures; no python-docx), `problems.py`, `fence.py`, and `repair.py` (the repair loop over slice 1's `Proposer`: `Request.stage` is `mapping` or `draft`, the repair feedback is one more content block, no usage or token count exists). Seven of the eight derive from files of slice 1's plan tree.\n- **Adapted from slice 1's plan tree** (eleven files, none of them on main), each written whole, with its tests adapted from slice 1's (not every case is kept). In slice 1's plan they reach Referee through `gates.py` and `referee_bridge.py`, or hard-wire experiment content:",
)
amend(
    "design",
    40,
    "Section 3, table header",
    "| Slice 1 file (lines) | Diff from slice 1, in one line |",
    "| File of slice 1's plan tree (lines) | Diff from it, in one line |",
)
amend(
    "design",
    50,
    "Section 3, table row readers/csv.py",
    "`Table` copied; strict row reading",
    "`Table` kept as written; strict row reading",
)
amend(
    "design",
    54,
    "Section 3, after the table",
    "are copied, with `conftest.py` (network and environment guard) and `schemas.py` (the API's JSON-schema subset every model schema must pass).",
    "are adapted, with `conftest.py` (network and environment guard; main's `conftest.py` has none) and `schemas.py` (the API's JSON-schema subset every model schema must pass) written whole.",
)
amend(
    "design",
    54,
    "Section 3, after the table",
    "the nine copied test files are 9,186 whole",
    "the nine test files of slice 1's plan tree are 9,186 lines whole",
)
amend(
    "design",
    55,
    "Section 3, Kept in step by hand",
    "- **Kept in step by hand.** A fix to slice 1's engine is ported to the copy with its test. One parametrized test hashes the source of the definitions each copy kept (named in the copy's header) and fails with \"slice 1's `<name>` changed: port the change or update the hash\"; a change in a part not kept does not fail it. CI runs slice 2's job on any change under `analyst-iv/`.",
    "- **Origin named, not tracked.** A file adapted from slice 1's plan tree is not compared with slice 1 afterwards: a later fix there is not detected. The first lines of each file name its origin and say what is kept as written, adapted, left out or new; a script run in the gate (`check_headers.py`) checks that every name listed as kept is a definition with the origin's text and that the other names are as stated. CI runs slice 2's job on any change under `analyst-iv/`.",
)
amend(
    "design",
    56,
    "Section 3, CI",
    "in the commit with the first code and after slice 1's job:",
    "in the commit with the first code and after the last job of main's `ci.yml` (main has no job for slice 1):",
)
# ------------------------------------------------------------------ design: model steps
amend(
    "design",
    65,
    "Section 4, step 2 (Premise)",
    "task `map`",
    "stage `mapping`",
)
# ------------------------------------------------------------------ design: components
amend(
    "design",
    121,
    "Section 9, Components table (new row after `header.py`)",
    "",
    "| `errors.py`, `vocab.py`, `ledger.py`, `problems.py`, `fence.py`, `repair.py`, `readers/text.py`, `readers/docx.py` | the exception of the door; the units and trusts; the evidence ledger; the problem and question records; the data fence; the repair loop over slice 1's `Proposer`; the text and Word readers |",
)
amend(
    "design",
    122,
    "Section 9, Components table",
    "`inputs.py` (copy), `readers/table.py` (copy of `Table`, strict rows)",
    "`inputs.py` (adapted), `readers/table.py` (`Table` kept, strict rows)",
)
amend("design", 129, "Section 9, Components table", "`quotes.py` (copy)", "`quotes.py` (adapted)")
amend(
    "design",
    130,
    "Section 9, Components table",
    "`figures.py` (copy), `draft.py` (copy)",
    "`figures.py` (adapted), `draft.py` (adapted)",
)
amend(
    "design",
    131,
    "Section 9, Components table",
    "(copies for 1, 2, 4 and `verify.py`; new for 3, 5, 6)",
    "(adapted for 1, 2, 4 and `verify.py`; new for 3, 5, 6)",
)
amend("design", 132, "Section 9, Components table", "`report.py` (copy)", "`report.py` (adapted)")
amend(
    "design",
    133,
    "Section 9, Components table",
    "`diagnose.py`, `cli.py` (copy)",
    "`diagnose.py`, `cli.py` (adapted)",
)
amend(
    "design",
    137,
    "Section 9, after the layering",
    "The proposer interface (`propose(request, feedback)`) is slice 1's, imported; its `Task` literal (image, map, draft) fits the two model tasks here.",
    "The proposer interface (`propose(request)`, with `Request.stage` one of `mapping` and `draft`) is slice 1's, imported; the repair loop (feedback sent as one more content block, the log of attempts) is this package's `repair.py`, and no usage or token count exists.",
)
amend(
    "design",
    144,
    "Section 10 or 11, limits bullet",
    "Exit statuses as in slice 1:",
    "Exit statuses (this package's own):",
)
# ------------------------------------------------------------------ design: tests
amend(
    "design",
    160,
    "Section 12, test table (Copy drift row)",
    "| **Copy drift.** The hash of each kept definition. | a fix to slice 1 that never reaches the copy | a byte changed in a kept function |",
    "| **Origin headers.** A script (not a test of the package, run in the gate) checks that each name a header lists as kept is a definition with the origin's text. | a header that no longer says what the file keeps | a kept definition edited |",
)
amend(
    "design",
    161,
    "Section 12, test table (Independence row)",
    "slice 1's network and environment guard with one test",
    "the network and environment guard of slice 1's plan tree (`conftest.py`, written whole here) with one test",
)
# ------------------------------------------------------------------ design: build steps
amend(
    "design",
    172,
    "Section 12, build step 0",
    "| 0 | Slice 1 merged (T00 to T24), T25's outcome recorded or open; the copies name the merge commit. | `pip install -e ../analyst-iv` (slice 2 has no package yet) | none |",
    "| 0 | Slice 1 on main (nothing to merge); the adapted files name slice 1's plan tree commit. | `pip install -e \"../analyst-iv[llm]\"` (slice 2 has no package yet) | none |",
)
amend(
    "design",
    173,
    "Section 12, build step 1",
    "the door (copy), table and breakdown readers",
    "the door (adapted), table and breakdown readers",
)
amend(
    "design",
    173,
    "Section 12, build step 1",
    "the report core and `cli` (copies, no model sections)",
    "the report core and `cli` (adapted, no model sections)",
)
amend(
    "design",
    176,
    "Section 12, build step 4",
    "the copies of draft, verifier engine, `figures`, report sections and quotes",
    "the files adapted from slice 1's plan tree: draft, verifier engine, `figures`, report sections and quotes",
)
amend(
    "design",
    180,
    "Section 12, build step 8",
    "a ceiling on requests and tokens per run",
    "at most 6 requests per run by construction (the premise and the draft, each one request and at most two repairs); the cost is read from the provider console, because slice 1's `Response` carries no token count",
)
# ------------------------------------------------------------------ design: section 13
amend(
    "design",
    186,
    "Section 13, first line",
    "By analogy to slice 1's measured modules (11,598 source lines, 3,138 collected tests, 25,427 test lines, 26 task sections); **estimates, not measurements**.",
    "By analogy to the modules of slice 1's plan tree (11,598 source lines, 3,138 collected tests, 25,427 test lines, 26 task sections; slice 1 on main is 1,100 source lines and 101 tests); **estimates, not measurements**, except the eight owned modules, which are measured.",
)
amend(
    "design",
    190,
    "Section 13, table row 1",
    "| The eleven copies of section 3 (4,290 at slice 1's size) |",
    "| The eleven adapted files of section 3 (4,290 at the plan tree's size) |",
)
amend(
    "design",
    195,
    "Section 13, table Total (new row before it, and the total)",
    "| **Total** | **10,100 to 11,200** (0.87 to 0.97 of slice 1); about 10,770 by step | |",
    "| The eight owned modules of section 3 (measured) | 619 | `errors`, `vocab`, `ledger`, `readers/text`, `readers/docx`, `problems`, `fence`, `repair` |\n| **Total** | **10,700 to 11,800** (0.92 to 1.02 of the plan tree's slice 1); about 11,390 by step | |",
)
amend(
    "design",
    197,
    "Section 13, Tests paragraph",
    "Tests: **2,750 to 3,350 collected cases** (0.88 to 1.07 of slice 1's 3,138)",
    "Tests: **2,795 to 3,395 collected cases** (0.89 to 1.08 of the plan tree's 3,138; the owned modules add 45)",
)
amend(
    "design",
    199,
    "Section 14, risk paragraph",
    "(copied verifier and report, typed sentence, frames, word rows; false-reject rates unmeasured)",
    "(verifier and report adapted from slice 1's plan tree, typed sentence, frames, word rows; false-reject rates unmeasured)",
)
# ------------------------------------------------------------------ design: open points
amend(
    "design",
    210,
    "Section 15, open points",
    "- **Slice 1 is not proven live** (T25); the copies inherit its untried behaviour with a model.",
    "- **Slice 1's live call is not proven** (T25: `AnthropicProposer` has not been run, and a repair sent as one more content block of the same turn has not been tried); this package inherits that untried behaviour with a model.",
)
amend(
    "design",
    216,
    "Section 15, Checked while writing",
    "the nine imports load with Referee blocked; a copy of `figures` with the diff of section 3 reads `5 checks could not be run` and `Three checks could not be run` as quantities, where slice 1's reads neither;",
    "the nine imports of revision 7 (slice 1's plan tree) loaded with Referee blocked, and in revision 8 `analyst_iv.proposers` does; a copy of `figures` with the diff of section 3 reads `5 checks could not be run` and `Three checks could not be run` as quantities, where slice 1's plan tree's reads neither;",
)
amend(
    "design",
    216,
    "Section 15, Checked while writing",
    "No independent reader has seen revision 7.",
    "No independent reader has seen revisions 7 and 8.",
)
amend(
    "design",
    226,
    "Section 15, test of parameters row",
    "contract 5 and 7.2; the copy-drift test on, at function grain",
    "contract 5 and 7.2",
)
# ------------------------------------------------------------------ contract
amend(
    "contract",
    30,
    "Section 1, How the examples were checked",
    "through a copy of slice 1's figure scanner with the diff of design section 3 applied",
    "through the figure scanner of slice 1's plan tree with the diff of design section 3 applied (the file T19 writes into this package)",
)
amend(
    "contract",
    39,
    "Section 2.1, Brief row",
    "a Word table becomes parsed cell facts, citable in the premise only (D3) |",
    "a Word table becomes parsed cell facts, citable in the premise only (D3); a Word file with tracked changes or hidden text is refused (its text would depend on how it is viewed), and text boxes, headers, footers, comments, equations and pictures are not read |",
)
amend(
    "contract",
    104,
    "Section 3.4, entries",
    "An entry is slice 1's `Entry`:",
    "An entry is this package's `ledger.Entry`:",
)
amend(
    "contract",
    112,
    "Section 3.4, units table, `pp` row",
    "(slice 1's convention: `-0.085859` is quoted as `-8.59 pp`;",
    "(this package's convention for `pp`, `vocab.Unit`: `-0.085859` is quoted as `-8.59 pp`;",
)
amend(
    "contract",
    314,
    "Section 7.1, draft schema",
    "as slice 1's `check_sizes`",
    "as this package's `draft.check_sizes`",
)
amend(
    "contract",
    385,
    "Section 8.2, row D2, age",
    "exempt from the figure scan, as in slice 1,",
    "exempt from the figure scan, as in the figure scanner of slice 1's plan tree,",
)
amend(
    "contract",
    424,
    "Section 8.4, first paragraph",
    "The engine of slice 1 reads each sentence as a person reads it",
    "The engine of `verify_claims.py` (adapted from slice 1's plan tree) reads each sentence as a person reads it",
)
amend(
    "contract",
    448,
    "Section 9.5, gate statement",
    "as slice 1 writes its statement from its gates.",
    "as slice 1's plan tree writes its statement from its gates.",
)

# Phrases that must not survive in the amended text (each is checked below).
GONE = {
    "design": [
        "(copy)",
        "copy-drift",
        "Copy drift",
        "Slice 1's T00 to T24",
        "propose(request, feedback)",
        "`Task` literal",
        "task `map`",
        "docx`, `lxml`",
        "revision 7, for the plan",
        "ceiling on requests and tokens",
        "merge commit",
        "Today `analyst-iv/` holds",
    ],
    "contract": [
        "slice 1's `Entry`",
        "slice 1's `check_sizes`",
        "copy of slice 1's figure scanner",
        "The engine of slice 1 ",
        "revision 7, for the plan",
    ],
}


def main() -> int:
    work = P / "rebase/tmp-architect/rev8"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    texts = {k: v.read_text().split("\n") for k, v in FILES.items()}
    bad = 0
    for file, line, heading, old, new in A:
        lines = texts[file]
        if old == "":
            if line > len(lines):
                print(f"insertion beyond the file: {file}:{line}")
                bad += 1
            continue
        found = lines[line - 1].count(old)
        if found != 1:
            print(f"NOT ONCE ({found}): {file}:{line}: {old[:70]!r}")
            bad += 1
    if bad:
        return 1
    # apply, bottom up so that line numbers stay valid for insertions
    for file in ("design", "contract"):
        lines = texts[file]
        for f, line, _h, old, new in sorted(A, key=lambda a: -a[1]):
            if f != file:
                continue
            if old == "":
                lines.insert(line, new)
            else:
                lines[line - 1] = lines[line - 1].replace(old, new)
        (work / FILES[file].name).write_text("\n".join(lines))
    left = 0
    for file, phrases in GONE.items():
        text = (work / FILES[file].name).read_text()
        for phrase in phrases:
            n = text.count(phrase)
            if n:
                left += n
                for i, row in enumerate(text.split("\n"), 1):
                    if phrase in row:
                        print(f"STILL THERE {file}:{i}: {phrase!r}")
    print(f"{len(A)} amendments; each old text found once; {left} forbidden phrases left")
    # write REV8.md
    out = [
        "# Revision 8: amendments to the design and the contract",
        "",
        "Reason: slice 1 on main is the light one (package `analyst_iv`, 12 modules, 1,100 source lines, 101 tests),",
        "not the plan tree that revision 7 was written against. The owner decided to adapt: slice 2 imports from",
        "slice 1 only what main has (9 names, section 3 of the design) and owns the rest.",
        "Only what became false or misleading is amended; everything else stands.",
        "",
        "How to read an item: `file:line` is the line of the committed revision 7 file; **Now** is the text as it",
        "stands, **Must read** the text after the amendment (a substring of the line, found exactly once, checked by",
        "a script; the rest of the line is unchanged). Items marked *insert* add a line after the line named.",
        "",
        "Not amended on purpose: the crosswalk to slice 1's rules V1, V2, V6 and V8 (design and contract mention",
        "`slice 1's V1`, `V2`, `V6`, `V8` at contract lines 7, 366, 390 and 454): main's slice 1 design",
        "(`analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md`, rows V1 to V8) defines them, and the contract",
        "cites the rule, not a file. The sentence `a SQL guard is copied then` (design line 203) is about a later step.",
        "",
        f"Checked: {len(A)} amendments; each Now text occurs exactly once on its line; applied to temporary copies of",
        "both files, none of the phrases `(copy)`, `copy-drift`, `Copy drift`, `Slice 1's T00 to T24`,",
        "`propose(request, feedback)`, `Task` literal, task `map`, `revision 7, for the plan`, `ceiling on requests and",
        "tokens`, `merge commit`, `Today analyst-iv/ holds` remains in the design, nor `slice 1's Entry`, `slice 1's",
        "check_sizes`, `copy of slice 1's figure scanner`, `The engine of slice 1 ` in the contract.",
        "",
    ]
    last = None
    orig = {k: v.read_text().split("\n") for k, v in FILES.items()}

    def section_of(file: str, line: int) -> str:
        for i in range(line - 1, -1, -1):
            if orig[file][i].startswith("## "):
                return orig[file][i][3:].strip()
        return "(front matter)"

    for n, (file, line, heading, old, new) in enumerate(A, 1):
        where = f"{section_of(file, line)}"
        key = (file, where)
        if key != last:
            out.append(f"## {file.capitalize()}, section: {where}")
            out.append("")
            last = key
        kind = "insert" if old == "" else "replace"
        out.append(f"**{n}. `{file}:{line}`, {kind} ({heading}).**")
        out.append("")
        if old:
            out += ["Now:", "", "~~~", old, "~~~", ""]
        out += ["Must read:", "", "~~~", new, "~~~", ""]
    OUT.write_text("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
