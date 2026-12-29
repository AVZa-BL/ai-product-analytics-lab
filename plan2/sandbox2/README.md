# Product analytics portfolio

A home for portfolio projects in product analytics. Each project lives in its own folder with its own dependencies, tests and scripts, and is run from inside that folder. All data is synthetic; the repository contains no production, customer, or employer data.

## Projects

| Project | What it is | Status |
| --- | --- | --- |
| [`analytics-lab/`](analytics-lab/) | AI Product Analytics Lab: governed, reproducible product analytics across three synthetic business scenarios, with metric contracts, decision memos and trusted evaluation cases for AI-assisted analysis | Complete (100%) |
| [`referee/`](referee/) | Referee: a deterministic, rule-based reviewer for A/B/n experiment designs and readouts ("ruff for experiments") | In development, 100% by milestone count: all 5 milestones built; milestone 5, the narration layer, is built and tested offline and is counted as done by the user's decision; its model path has been run with a model once, on one synthetic report |
| [`tracewright/`](tracewright/) | Tracewright: proposes the tracking a new feature needs (events, properties, data types and the reasons) from its design documents and the current tracking plan, and reviews tracking plans with deterministic rules | About 50%. Proposer, reviewer and Google Sheets input built and tested offline; not yet run against a live model or a real sheet. Next: a trial on a real document and a real sheet |
| [`specwright/`](specwright/) | Specwright: drafts an experiment spec from a brief or a design document with a model; Referee's design rules and power plan check the draft, and a quote that is not in the document, a number without evidence, or approximate wording never becomes a value | Tested offline, and run against a live model on its seven synthetic example briefs (the API accepts the request; results in its README); never tried on a real plan |
| [`analyst-iv/`](analyst-iv/) | Analyst-IV: reads an experiment's inputs and writes a readout whose every sentence cites evidence from Referee's review and is checked by code | Slice 1 of 3 built and tested offline; not yet run against a live model |
| [`analyst-iv-diagnose/`](analyst-iv-diagnose/) | Analyst-IV Diagnose: reads the strict files of a metric that moved between two windows and writes a diagnosis of where it moved, whether the move is outside its usual range and which logged changes coincide with it; the model writes the sentences and code checks every figure, citation and listed word | Slice 2 of 3 built and tested offline; not yet run against a live model |

The percentages are approximate, give or take 10 points: the share of each project's own milestones that are built, counting a milestone that is built but not yet verified (Tracewright's Google Sheets input) as half; Referee's narration layer, built and run with a model once on one synthetic report, is counted as done by the user's decision, an exception to that rule. They say nothing about effort or quality, and they move when a project's plan changes.

Start with the lab's [README](analytics-lab/README.md), or go straight to its [getting-started guide](analytics-lab/docs/getting_started.md). The [Referee](referee/README.md), [Tracewright](tracewright/README.md), [Specwright](specwright/README.md) and [Analyst-IV Diagnose](analyst-iv-diagnose/README.md) READMEs show their status and how to run them.

## How the repository is organised

- `analytics-lab/`, `referee/` and `tracewright/` are independent projects, each with its own `pyproject.toml`, tests and virtual environment. `specwright/` builds on `referee/` (through a few pinned names) and `tracewright/` (its document reader and quote check), which are installed from their folders first. `analyst-iv-diagnose/` builds on `analyst-iv/` only (nine names, listed in its README), which is installed from its folder first. The lab also keeps its own scripts and `.gitignore`.
- `.github/workflows/ci.yml` is the single CI workflow. GitHub reads workflows only from the repository root, so each job's steps start inside its project's folder.
- `SECURITY.md` is the reporting policy for the whole repository.
