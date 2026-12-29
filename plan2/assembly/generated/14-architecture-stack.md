## Architecture

A run reads its files (all or nothing), asks the model for the premise (only when a brief is given), computes the entries of the evidence ledger, lets the gates decide what may be said, asks the model to draft the sections from the ledger and the gate statement alone, checks every sentence with the 6 checks (a sentence that fails goes back with its reasons at most 2 times, then is dropped and listed by code and place), and writes `diagnosis.md` and `diagnosis.json` (design 5). The package is 45 modules in `src/analyst_iv_diagnose/` (15,912 lines); each line below is the first paragraph of the module's own docstring, grouped by the part of the run it belongs to.

**The command and the pipeline.** What a user starts and what runs a diagnosis from the files to the report.

| Module | What it holds |
| --- | --- |
| `__init__.py` | Analyst's IV Diagnose: where a metric moved, with every figure computed by code. |
| `__main__.py` | `python -m analyst_iv_diagnose`: the same entry as the `analyst-iv-diagnose` script. |
| `cli.py` | `analyst-iv-diagnose diagnose`: one flag per input role, the exit codes and the status line. |
| `diagnose.py` | The pipeline: read, premise, compute, gates, draft, verify, report. |

**Shared leaves.** Small modules that most others import.

| Module | What it holds |
| --- | --- |
| `errors.py` | The one exception every reader and the inputs door share. |
| `vocab.py` | Closed vocabularies shared by modules that cannot import each other. |
| `parameters.py` | Parameters, registered lists and caps as data. A leaf: imports nothing of the package. |
| `periods.py` | ISO date and week grammar, the windows of a run, weekday composition. A leaf below `header`. |
| `figures.py` | Literal-preserving number matcher, cell grammar and hedge detection (pure leaf). |
| `fence.py` | Untrusted text reaches a prompt only inside a block bound to its own digest. |
| `quotes.py` | The quote check: a quotation is a verbatim snippet of one paragraph, or it is nothing. |
| `problems.py` | The records that say what is wrong with a model answer and what must be asked. |

**Reading the files.** Every file is checked and read before any model call, all or nothing.

| Module | What it holds |
| --- | --- |
| `inputs.py` | The door: every file is checked and read before any model call; all or nothing. |
| `header.py` | The run header: closed keys, each once; a missing needed key is a Question (exit 5). |
| `readers/__init__.py` | Readers of the strict input files: rows to typed tables. |
| `readers/table.py` | Strict rows of a CSV: the typed table every CSV role arrives as. |
| `readers/breakdown.py` | Breakdown rows to a typed table. Gaps and duplicates are KEPT: `rows_complete` judges them. |
| `readers/retention.py` | The retention table: counts only; a blank `retained` is a missing cell, never zero. |
| `readers/changelog.py` | The change log: events enter only through this file, numbered ev1.. in file order. |
| `readers/players.py` | The players file: `player_id,date,first_seen`, one row per player and active day. |
| `readers/text.py` | Plain text and Markdown: one fact per paragraph (blank-line separated). |
| `readers/docx.py` | Word brief: the paragraphs and the cells of the tables of the body become facts. |

**What code computes.** Every figure of a diagnosis is computed here and never by the model.

| Module | What it holds |
| --- | --- |
| `quality.py` | The seven data checks and their three states; all seven entries exist from the first run. |
| `decompose.py` | Contribution and shares (additive), ratio split, effects, reversal, Shapley engine, funnel. |
| `rank.py` | The usual range: rank entry, onset over the pair of windows, base-window check, looks. |
| `events.py` | Relations, candidates, the chance count and coverage of the change log. |
| `lifecycle.py` | Lifecycle accounting of the players active in a window: flows of two transitions. |
| `cohorts.py` | Retention cells and intervals, the same-age comparison, the retention range, the event contrast and the installs timing. Standard library only; intervals are the one place a float is used. |

**The ledger and the gates.** The results become entries, and code decides what may be said about them.

| Module | What it holds |
| --- | --- |
| `ledger.py` | The evidence ledger: numbered facts that every sentence of a diagnosis has to cite. |
| `locations.py` | The location grammar and the 18 entry families as data. |
| `computed_table.py` | Typed results to `Fact`s, in the fixed order of the families, with withholding and top cuts. |
| `hypotheses.py` | The cause table, the fits and the rivals. Reads the entries of the ledger built so far. |
| `gates.py` | What code decides may be said: checks, ranges, blockers, the premise state, the allowed actions, the seven conditions and the `gate` entries. |

**The model layer.** The two model steps, the repair loop and the checks of a sentence.

| Module | What it holds |
| --- | --- |
| `premise.py` | The premise task: what the model is asked, which of its quotations are kept, and what each kept quotation is read against. |
| `draft.py` | The typed sentence, the closed sets of a run and the draft prompt. |
| `repair.py` | The repair loop of the model tasks, on slice 1's proposers. |
| `verify.py` | The verifier composed, and the draft step: ask, verify, repair, drop, verify again. |
| `verify_evidence.py` | D1: every sentence cites at least one entry, each once and at most MAX_CITES of them, no cited entry is missing or withheld, every id the text writes is cited, the text is within its cap, and a conclusion cites only what the body of the draft cites. |
| `verify_figures.py` | D2 (every figure, date and period token of a sentence is a cited entry's), D3 (parsed entries stand only in the premise) and D4 (a figure carries the hedge of the figure it quotes). |
| `verify_binding.py` | Check 3: binding. The kinds, the typed fields and the cited locations agree with each other. |
| `verify_claims.py` | Check 4: the words of a sentence (D6, D8, D9, D10, D12, D13, D14, D15, D18 and D19; the word classes of the contract). |
| `verify_gates.py` | Check 5: gates. What the failed checks, the range of the headline and the brief allow to say. |
| `verify_reasons.py` | Check 6: reasons and actions. A hypothesis is typed as the cause table says, a typed field stands only in its place, and an action is one that the gates allow and is typed as its kind needs. |

**What is printed.** Code writes the tables, flags and limits and the two output files.

| Module | What it holds |
| --- | --- |
| `tables.py` | What code prints: the tables, lines and fixed texts of the report. Pure. |
| `report.py` | The report: diagnosis.md and diagnosis.json from one Diagnosis, the check of the final text and the files. |

**What it takes from slice 1.** The package imports 9 names from `analyst_iv` (slice 1 as it stands on main) and nothing else: `__version__` and, from `proposers`, `AnthropicProposer`, `DEFAULT_MODEL`, `Proposer`, `ProposerError`, `ReplayProposer`, `Request`, `Response`, `text_block`. It assigns to no attribute of a slice 1 module, and with Referee, numpy, scipy, yaml and the SDK blocked `analyst_iv.proposers` still loads; the tests of T00 keep it so. Slice 1 is never edited.

## Tech stack

Python 3.12 only (`requires-python = ">=3.12,<3.13"` in `pyproject.toml`); the standard library for CSV, dates, numbers and JSON, and for the intervals, which are the one place a float is used. One runtime dependency, `defusedxml>=0.7,<1` (the Word reader imports it). The `dev` extra adds `pytest>=8.3,<9`, `ruff>=0.12,<1`. Slice 1 is installed beside it, from its folder, with its `llm` extra (the SDK), and is not declared as a dependency; Referee is neither installed nor imported. One console script, `analyst-iv-diagnose` = `analyst_iv_diagnose.cli:main`. The suite was run with pytest 8.4.2 and Python 3.12.3. One CI job, `analyst-iv-diagnose-quality-gate`.
