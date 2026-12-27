# Revision 8: amendments to the design and the contract

Reason: slice 1 on main is the light one (package `analyst_iv`, 12 modules, 1,100 source lines, 101 tests),
not the plan tree that revision 7 was written against. The owner decided to adapt: slice 2 imports from
slice 1 only what main has (9 names, section 3 of the design) and owns the rest.
Only what became false or misleading is amended; everything else stands.

How to read an item: `file:line` is the line of the committed revision 7 file; **Now** is the text as it
stands, **Must read** the text after the amendment (a substring of the line, found exactly once, checked by
a script; the rest of the line is unchanged). Items marked *insert* add a line after the line named.

Not amended on purpose: the crosswalk to slice 1's rules V1, V2, V6 and V8 (design and contract mention
`slice 1's V1`, `V2`, `V6`, `V8` at contract lines 7, 366, 390 and 454): main's slice 1 design
(`analyst-iv/docs/design/2026-11-27-analyst-iv-slice1-design.md`, rows V1 to V8) defines them, and the contract
cites the rule, not a file. The sentence `a SQL guard is copied then` (design line 203) is about a later step.

Checked: 48 amendments; each Now text occurs exactly once on its line; applied to temporary copies of
both files, none of the phrases `(copy)`, `copy-drift`, `Copy drift`, `Slice 1's T00 to T24`,
`propose(request, feedback)`, `Task` literal, task `map`, `revision 7, for the plan`, `ceiling on requests and
tokens`, `merge commit`, `Today analyst-iv/ holds` remains in the design, nor `slice 1's Entry`, `slice 1's
check_sizes`, `copy of slice 1's figure scanner`, `The engine of slice 1 ` in the contract.

## Design, section: (front matter)

**1. `design:3`, replace (Status line).**

Now:

~~~
Status: revision 7, for the plan.
~~~

Must read:

~~~
Status: revision 8, for the plan.
~~~

**2. `design:3`, replace (Status line).**

Now:

~~~
**Depends on the merge of slice 1** (T00 to T24 merged, T25's outcome recorded or stated open); nothing below is installed, tested or put in CI before.
~~~

Must read:

~~~
**Depends on slice 1 as it is on main** (package `analyst_iv`: `__version__` and the module `proposers`, section 3; slice 1 is not edited); nothing below is installed, tested or put in CI before.
~~~

**3. `design:3`, replace (Status line).**

Now:

~~~
revision 7 was checked by scripts only (section 15).
~~~

Must read:

~~~
revisions 7 and 8 were checked by scripts only (section 15).
~~~

## Contract, section: (front matter)

**4. `contract:3`, replace (Status line).**

Now:

~~~
Status: revision 7, for the plan.
~~~

Must read:

~~~
Status: revision 8, for the plan.
~~~

## Design, section: 2. Decisions already made with the owner

**5. `design:25`, replace (Section 2, row 6 (Reuse path)).**

Now:

~~~
**Copy everything that is entangled with experiments** (section 3): slice 1 stays untouched, each copy states its diff, later fixes are ported by hand. **Cost told: about 3,600 source and 7,900 test lines (31% of slice 1). Found since: `figures.py` hard-codes experiment vocabulary and is copied too: about 4,300 and 9,000 lines (37% and 35%), about 5,500 to 5,900 source lines after adaptation (section 13).** Not taken: 18 lines added and 13 removed in three slice 1 files would let seven more modules import without Referee (slice 1 stays untouched).
~~~

Must read:

~~~
**Adapt what slice 1 on main does not have** (section 3): slice 1 stays untouched, and only its module `proposers` and its `__version__` are imported (9 names); a file taken from slice 1's plan tree is written whole into this package and its first lines name the origin and what is kept; no file is copied from main. **Cost told: eleven files adapted from slice 1's plan tree (about 4,300 source and 9,000 test lines there, about 5,500 to 5,900 source lines after adaptation, section 13), and eight modules that main's slice 1 lacks (619 source and 616 test lines, section 3).** Not taken: changes to slice 1 on main (it stays untouched, so the ledger, the Word reader and the repair loop are this package's own).
~~~

## Design, section: 3. Independence and reuse

**6. `design:35`, replace (Section 3, Precondition).**

Now:

~~~
Slice 1's T00 to T24 are merged to main and T25's outcome is recorded (or stated open). Today `analyst-iv/` holds `docs/` only: nothing to install. Each copy names the merge commit of its slice 1 file; every count below is re-taken at step 0
~~~

Must read:

~~~
Slice 1 is on main as it stands: package `analyst_iv`, 12 modules, 1,100 source lines, 101 tests; it is not edited. Each file adapted from slice 1's plan tree names that tree's commit (d9a6907) in its first lines; every count below is re-taken at step 0
~~~

**7. `design:37`, replace (Section 3, Imported).**

Now:

~~~
- **Imported** from `analyst_iv` (no experiment logic): `vocab`, `errors`, `ledger`, `fence`, `problems`, `proposers`, `repair`, `readers.text`, `readers.docx`. With `referee`, `numpy`, `scipy`, `yaml` and `anthropic` set to `None` in `sys.modules` these nine load in 0.1 to 0.15 s, add only `docx`, `lxml` and `typing_extensions`, and reach no module that imports Referee (the two readers also load `analyst_iv.figures`; slice 2's own code uses its copy). Accepted: the two readers' refusal messages say "the test"; `--model` defaults to slice 1's `DEFAULT_MODEL`; slice 2 never assigns to an attribute of an `analyst_iv` module.
~~~

Must read:

~~~
- **Imported** from `analyst_iv`, and nothing else: `__version__`, and from `proposers` the names `Proposer`, `ProposerError`, `Request`, `Response`, `text_block`, `ReplayProposer`, `AnthropicProposer` and `DEFAULT_MODEL` (9 names). With `referee`, `numpy`, `scipy`, `yaml` and `anthropic` set to `None` in `sys.modules`, `analyst_iv.proposers` loads (a test); the SDK is imported only inside `AnthropicProposer.propose`. Accepted: `--model` defaults to slice 1's `DEFAULT_MODEL`; slice 2 never assigns to an attribute of an `analyst_iv` module; a script lists every `analyst_iv` import of `src/` and `tests/` and refuses any name outside these 9.
~~~

**8. `design:38`, replace (Section 3, Copied).**

Now:

~~~
- **Copied** (eleven), each with its tests adapted from slice 1's (not every case is kept). They reach Referee through `gates.py` and `referee_bridge.py`, or hard-wire experiment content:
~~~

Must read:

~~~
- **Newly owned** (eight modules that slice 1 on main does not have, 619 source and 616 test lines): `errors.py`, `vocab.py`, `ledger.py` (entries with `text`, `file`, `location`, `withheld`, ids `E<n>`), `readers/text.py`, `readers/docx.py` (paragraphs and table cells of a Word file as facts; refuses tracked changes and hidden text; reads neither text boxes, headers, footers, comments, equations nor pictures; no python-docx), `problems.py`, `fence.py`, and `repair.py` (the repair loop over slice 1's `Proposer`: `Request.stage` is `mapping` or `draft`, the repair feedback is one more content block, no usage or token count exists). Seven of the eight derive from files of slice 1's plan tree.
- **Adapted from slice 1's plan tree** (eleven files, none of them on main), each written whole, with its tests adapted from slice 1's (not every case is kept). In slice 1's plan they reach Referee through `gates.py` and `referee_bridge.py`, or hard-wire experiment content:
~~~

**9. `design:40`, replace (Section 3, table header).**

Now:

~~~
| Slice 1 file (lines) | Diff from slice 1, in one line |
~~~

Must read:

~~~
| File of slice 1's plan tree (lines) | Diff from it, in one line |
~~~

**10. `design:50`, replace (Section 3, table row readers/csv.py).**

Now:

~~~
`Table` copied; strict row reading
~~~

Must read:

~~~
`Table` kept as written; strict row reading
~~~

**11. `design:54`, replace (Section 3, after the table).**

Now:

~~~
are copied, with `conftest.py` (network and environment guard) and `schemas.py` (the API's JSON-schema subset every model schema must pass).
~~~

Must read:

~~~
are adapted, with `conftest.py` (network and environment guard; main's `conftest.py` has none) and `schemas.py` (the API's JSON-schema subset every model schema must pass) written whole.
~~~

**12. `design:54`, replace (Section 3, after the table).**

Now:

~~~
the nine copied test files are 9,186 whole
~~~

Must read:

~~~
the nine test files of slice 1's plan tree are 9,186 lines whole
~~~

**13. `design:55`, replace (Section 3, Kept in step by hand).**

Now:

~~~
- **Kept in step by hand.** A fix to slice 1's engine is ported to the copy with its test. One parametrized test hashes the source of the definitions each copy kept (named in the copy's header) and fails with "slice 1's `<name>` changed: port the change or update the hash"; a change in a part not kept does not fail it. CI runs slice 2's job on any change under `analyst-iv/`.
~~~

Must read:

~~~
- **Origin named, not tracked.** A file adapted from slice 1's plan tree is not compared with slice 1 afterwards: a later fix there is not detected. The first lines of each file name its origin and say what is kept as written, adapted, left out or new; a script run in the gate (`check_headers.py`) checks that every name listed as kept is a definition with the origin's text and that the other names are as stated. CI runs slice 2's job on any change under `analyst-iv/`.
~~~

**14. `design:56`, replace (Section 3, CI).**

Now:

~~~
in the commit with the first code and after slice 1's job:
~~~

Must read:

~~~
in the commit with the first code and after the last job of main's `ci.yml` (main has no job for slice 1):
~~~

## Design, section: 5. Pipeline

**15. `design:65`, replace (Section 4, step 2 (Premise)).**

Now:

~~~
task `map`
~~~

Must read:

~~~
stage `mapping`
~~~

## Design, section: 9. Components

**16. `design:121`, insert (Section 9, Components table (new row after `header.py`)).**

Must read:

~~~
| `errors.py`, `vocab.py`, `ledger.py`, `problems.py`, `fence.py`, `repair.py`, `readers/text.py`, `readers/docx.py` | the exception of the door; the units and trusts; the evidence ledger; the problem and question records; the data fence; the repair loop over slice 1's `Proposer`; the text and Word readers |
~~~

**17. `design:122`, replace (Section 9, Components table).**

Now:

~~~
`inputs.py` (copy), `readers/table.py` (copy of `Table`, strict rows)
~~~

Must read:

~~~
`inputs.py` (adapted), `readers/table.py` (`Table` kept, strict rows)
~~~

**18. `design:129`, replace (Section 9, Components table).**

Now:

~~~
`quotes.py` (copy)
~~~

Must read:

~~~
`quotes.py` (adapted)
~~~

**19. `design:130`, replace (Section 9, Components table).**

Now:

~~~
`figures.py` (copy), `draft.py` (copy)
~~~

Must read:

~~~
`figures.py` (adapted), `draft.py` (adapted)
~~~

**20. `design:131`, replace (Section 9, Components table).**

Now:

~~~
(copies for 1, 2, 4 and `verify.py`; new for 3, 5, 6)
~~~

Must read:

~~~
(adapted for 1, 2, 4 and `verify.py`; new for 3, 5, 6)
~~~

**21. `design:132`, replace (Section 9, Components table).**

Now:

~~~
`report.py` (copy)
~~~

Must read:

~~~
`report.py` (adapted)
~~~

**22. `design:133`, replace (Section 9, Components table).**

Now:

~~~
`diagnose.py`, `cli.py` (copy)
~~~

Must read:

~~~
`diagnose.py`, `cli.py` (adapted)
~~~

**23. `design:137`, replace (Section 9, after the layering).**

Now:

~~~
The proposer interface (`propose(request, feedback)`) is slice 1's, imported; its `Task` literal (image, map, draft) fits the two model tasks here.
~~~

Must read:

~~~
The proposer interface (`propose(request)`, with `Request.stage` one of `mapping` and `draft`) is slice 1's, imported; the repair loop (feedback sent as one more content block, the log of attempts) is this package's `repair.py`, and no usage or token count exists.
~~~

## Design, section: 10. Error handling

**24. `design:144`, replace (Section 10 or 11, limits bullet).**

Now:

~~~
Exit statuses as in slice 1:
~~~

Must read:

~~~
Exit statuses (this package's own):
~~~

## Design, section: 11. Testing

**25. `design:160`, replace (Section 12, test table (Copy drift row)).**

Now:

~~~
| **Copy drift.** The hash of each kept definition. | a fix to slice 1 that never reaches the copy | a byte changed in a kept function |
~~~

Must read:

~~~
| **Origin headers.** A script (not a test of the package, run in the gate) checks that each name a header lists as kept is a definition with the origin's text. | a header that no longer says what the file keeps | a kept definition edited |
~~~

**26. `design:161`, replace (Section 12, test table (Independence row)).**

Now:

~~~
slice 1's network and environment guard with one test
~~~

Must read:

~~~
the network and environment guard of slice 1's plan tree (`conftest.py`, written whole here) with one test
~~~

## Design, section: 12. Build order

**27. `design:172`, replace (Section 12, build step 0).**

Now:

~~~
| 0 | Slice 1 merged (T00 to T24), T25's outcome recorded or open; the copies name the merge commit. | `pip install -e ../analyst-iv` (slice 2 has no package yet) | none |
~~~

Must read:

~~~
| 0 | Slice 1 on main (nothing to merge); the adapted files name slice 1's plan tree commit. | `pip install -e "../analyst-iv[llm]"` (slice 2 has no package yet) | none |
~~~

**28. `design:173`, replace (Section 12, build step 1).**

Now:

~~~
the door (copy), table and breakdown readers
~~~

Must read:

~~~
the door (adapted), table and breakdown readers
~~~

**29. `design:173`, replace (Section 12, build step 1).**

Now:

~~~
the report core and `cli` (copies, no model sections)
~~~

Must read:

~~~
the report core and `cli` (adapted, no model sections)
~~~

**30. `design:176`, replace (Section 12, build step 4).**

Now:

~~~
the copies of draft, verifier engine, `figures`, report sections and quotes
~~~

Must read:

~~~
the files adapted from slice 1's plan tree: draft, verifier engine, `figures`, report sections and quotes
~~~

**31. `design:180`, replace (Section 12, build step 8).**

Now:

~~~
a ceiling on requests and tokens per run
~~~

Must read:

~~~
at most 6 calls of `propose()` per run by construction (the premise and the draft, each one call and at most two repairs; the SDK may retry a call, so this does not bound HTTP requests); the cost is read from the provider console, because slice 1's `Response` carries no token count
~~~

## Design, section: 13. Size

**32. `design:186`, replace (Section 13, first line).**

Now:

~~~
By analogy to slice 1's measured modules (11,598 source lines, 3,138 collected tests, 25,427 test lines, 26 task sections); **estimates, not measurements**.
~~~

Must read:

~~~
By analogy to the modules of slice 1's plan tree (11,598 source lines, 3,138 collected tests, 25,427 test lines, 26 task sections; slice 1 on main is 1,100 source lines and 101 tests); **estimates, not measurements**, except the eight owned modules, which are measured.
~~~

**33. `design:190`, replace (Section 13, table row 1).**

Now:

~~~
| The eleven copies of section 3 (4,290 at slice 1's size) |
~~~

Must read:

~~~
| The eleven adapted files of section 3 (4,290 at the plan tree's size) |
~~~

**34. `design:195`, replace (Section 13, table Total (new row before it, and the total)).**

Now:

~~~
| **Total** | **10,100 to 11,200** (0.87 to 0.97 of slice 1); about 10,770 by step | |
~~~

Must read:

~~~
| The eight owned modules of section 3 (measured) | 619 | `errors`, `vocab`, `ledger`, `readers/text`, `readers/docx`, `problems`, `fence`, `repair` |
| **Total** | **10,700 to 11,800** (0.92 to 1.02 of the plan tree's slice 1); about 11,390 by step | |
~~~

**35. `design:197`, replace (Section 13, Tests paragraph).**

Now:

~~~
Tests: **2,750 to 3,350 collected cases** (0.88 to 1.07 of slice 1's 3,138)
~~~

Must read:

~~~
Tests: **2,795 to 3,395 collected cases** (0.89 to 1.08 of the plan tree's 3,138; the owned modules add 45)
~~~

**36. `design:199`, replace (Section 14, risk paragraph).**

Now:

~~~
(copied verifier and report, typed sentence, frames, word rows; false-reject rates unmeasured)
~~~

Must read:

~~~
(verifier and report adapted from slice 1's plan tree, typed sentence, frames, word rows; false-reject rates unmeasured)
~~~

## Design, section: 15. What is not verified

**37. `design:210`, replace (Section 15, open points).**

Now:

~~~
- **Slice 1 is not proven live** (T25); the copies inherit its untried behaviour with a model.
~~~

Must read:

~~~
- **Slice 1's live call is not proven** (T25: `AnthropicProposer` has not been run, and a repair sent as one more content block of the same turn has not been tried); this package inherits that untried behaviour with a model.
~~~

**38. `design:216`, replace (Section 15, Checked while writing).**

Now:

~~~
the nine imports load with Referee blocked; a copy of `figures` with the diff of section 3 reads `5 checks could not be run` and `Three checks could not be run` as quantities, where slice 1's reads neither;
~~~

Must read:

~~~
the nine imports of revision 7 (slice 1's plan tree) loaded with Referee blocked, and in revision 8 `analyst_iv.proposers` does; a copy of `figures` with the diff of section 3 reads `5 checks could not be run` and `Three checks could not be run` as quantities, where slice 1's plan tree's reads neither;
~~~

**39. `design:216`, replace (Section 15, Checked while writing).**

Now:

~~~
No independent reader has seen revision 7.
~~~

Must read:

~~~
No independent reader has seen revisions 7 and 8.
~~~

## Design, section: 16. Defaults taken

**40. `design:226`, replace (Section 15, test of parameters row).**

Now:

~~~
contract 5 and 7.2; the copy-drift test on, at function grain
~~~

Must read:

~~~
contract 5 and 7.2
~~~

## Contract, section: 1. Notation and the test case

**41. `contract:30`, replace (Section 1, How the examples were checked).**

Now:

~~~
through a copy of slice 1's figure scanner with the diff of design section 3 applied
~~~

Must read:

~~~
through the figure scanner of slice 1's plan tree with the diff of design section 3 applied (the file T19 writes into this package)
~~~

## Contract, section: 2. Inputs

**42. `contract:39`, replace (Section 2.1, Brief row).**

Now:

~~~
a Word table becomes parsed cell facts, citable in the premise only (D3) |
~~~

Must read:

~~~
a Word table becomes parsed cell facts, citable in the premise only (D3); a Word file with tracked changes or hidden text is refused (its text would depend on how it is viewed), and text boxes, headers, footers, comments, equations and pictures are not read |
~~~

## Contract, section: 3. Entries

**43. `contract:104`, replace (Section 3.4, entries).**

Now:

~~~
An entry is slice 1's `Entry`:
~~~

Must read:

~~~
An entry is this package's `ledger.Entry`:
~~~

**44. `contract:112`, replace (Section 3.4, units table, `pp` row).**

Now:

~~~
(slice 1's convention: `-0.085859` is quoted as `-8.59 pp`;
~~~

Must read:

~~~
(this package's convention for `pp`, `vocab.Unit`: `-0.085859` is quoted as `-8.59 pp`;
~~~

## Contract, section: 7. The sentence

**45. `contract:314`, replace (Section 7.1, draft schema).**

Now:

~~~
as slice 1's `check_sizes`
~~~

Must read:

~~~
as this package's `draft.check_sizes`
~~~

## Contract, section: 8. Rules

**46. `contract:385`, replace (Section 8.2, row D2, age).**

Now:

~~~
exempt from the figure scan, as in slice 1,
~~~

Must read:

~~~
exempt from the figure scan, as in the figure scanner of slice 1's plan tree,
~~~

**47. `contract:424`, replace (Section 8.4, first paragraph).**

Now:

~~~
The engine of slice 1 reads each sentence as a person reads it
~~~

Must read:

~~~
The engine of `verify_claims.py` (adapted from slice 1's plan tree) reads each sentence as a person reads it
~~~

**48. `contract:448`, replace (Section 9.5, gate statement).**

Now:

~~~
as slice 1 writes its statement from its gates.
~~~

Must read:

~~~
as slice 1's plan tree writes its statement from its gates.
~~~
