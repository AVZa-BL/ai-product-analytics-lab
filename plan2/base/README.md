# Product analytics portfolio

A home for portfolio projects in product analytics. Each project lives in its own folder with its own dependencies, tests and scripts, and is run from inside that folder. All data is synthetic; the repository contains no production, customer, or employer data.

## Projects

| Project | What it is | Status |
| --- | --- | --- |
| [`analytics-lab/`](analytics-lab/) | AI Product Analytics Lab: governed, reproducible product analytics across three synthetic business scenarios, with metric contracts, decision memos and trusted evaluation cases for AI-assisted analysis | Complete (100%) |
| [`referee/`](referee/) | Referee: a deterministic, rule-based reviewer for A/B/n experiment designs and readouts ("ruff for experiments") | In development, about 80%: milestones 1 to 4 of 5 built; milestone 5, the narration layer, is built and tested offline and is not counted as done, because its model path has never been run with a model |
| [`tracewright/`](tracewright/) | Tracewright: proposes the tracking a new feature needs (events, properties, data types and the reasons) from its design documents and the current tracking plan, and reviews tracking plans with deterministic rules | About 50%. Proposer, reviewer and Google Sheets input built and tested offline; not yet run against a live model or a real sheet. Next: a trial on a real document and a real sheet |
| [`specwright/`](specwright/) | Specwright: drafts an experiment spec from a brief or a design document with a model; Referee's design rules and power plan check the draft, and a quote that is not in the document, a number without evidence, or approximate wording never becomes a value | Tested offline, and run against a live model on its seven synthetic example briefs (the API accepts the request; results in its README); never tried on a real plan |
| [`analyst-iv/`](analyst-iv/) | Analyst's IV (Inner Voice): reads the inputs of an A/B test (a results CSV, a Word brief, a dashboard screenshot, a written description) in the formats its README lists, refuses a file it cannot read exactly, and writes a readout of observations, reasons, conclusions and recommendations; a model writes the prose, code checks every number and every sentence against the evidence (numbers Referee computes are recomputed by code), within the limits its README lists (a paraphrase of a forbidden wording is not caught), and Referee's verdict limits what may be concluded and recommended (a per-arm summary gets a readout without a Referee verdict) | Slice 1 of 3 (experiment readouts). Built and tested offline only: hand-written replays and a mocked transport; never run against a live model or a real experiment |

The percentages are approximate, give or take 10 points: the share of each project's own milestones that are built, counting a milestone that is built but not yet verified (Tracewright's Google Sheets input) as half; Referee's narration layer, built but never run with a model, is not counted. They say nothing about effort or quality, and they move when a project's plan changes.

Start with the lab's [README](analytics-lab/README.md), or go straight to its [getting-started guide](analytics-lab/docs/getting_started.md). The [Referee](referee/README.md), [Tracewright](tracewright/README.md), [Specwright](specwright/README.md) and [Analyst's IV](analyst-iv/README.md) READMEs show their status and how to run them.

## How the repository is organised

- `analytics-lab/`, `referee/` and `tracewright/` are independent projects, each with its own `pyproject.toml`, tests and virtual environment. `specwright/` builds on `referee/` (through a few pinned names) and `tracewright/` (its document reader and quote check), which are installed from their folders first. `analyst-iv/` builds on `referee/` only (it runs Referee's reviews and reads their findings), installed from its folder first; it does not use `tracewright/` or `analytics-lab/`. The lab also keeps its own scripts and `.gitignore`.
- `.github/workflows/ci.yml` is the single CI workflow. GitHub reads workflows only from the repository root, so each job's steps start inside its project's folder.
- `SECURITY.md` is the reporting policy for the whole repository.
