# Analyst-IV

Analyst-IV reads an experiment's inputs (a brief, Word files, CSVs, chart images) and writes a
readout: observations, reasons, conclusions and recommendations. The model drafts; code checks every
sentence against an evidence ledger built from Referee's review, and what fails is repaired or removed.

**Status:** slice 1 of 3 (experiment readout), tested offline with saved model responses. Not yet
run against a live model.

## How it works

```
inputs ─► read ─► evidence ledger ─► map to Referee ─► run Referee ─► draft ─► verify ─► report
                       ▲                                              ▲            │
                       └───────── computed entries (Referee) ─────────┘            │
                                                         failed sentences, as text ┘ (at most 2 repairs)
```

Design: [`docs/design/2026-11-27-analyst-iv-slice1-design.md`](docs/design/2026-11-27-analyst-iv-slice1-design.md).

## Install

Python 3.12. Referee is a sibling and is installed from its folder:

```bash
python -m pip install -e ../referee -e '.[dev]'
```

## Offline demo

Runs Referee on its planted fixture and replays a saved draft; no model is called.

```bash
python -m analyst_iv readout --data ../referee/tests/data/hybrid_offer_page_5000 \
  --experiment-id hybrid_offer_page --spec ../referee/examples/offer-page-results.yaml \
  --as-of 2026-06-30T00:00:00Z --replay examples/replays/offer-page.json --out out/
```

Without `--replay` the model `claude-opus-5-5` is called through the `anthropic` SDK
(`pip install -e '.[llm]'`). Credentials come only from the environment the SDK reads
(`ant auth login`, or `ANTHROPIC_API_KEY`). Without `--spec`, pass `--doc FILE` (repeatable) and the
documents are mapped to a Referee spec first; any missing, ambiguous or image-only value stops the
run with a question.

| Exit | Status | Meaning |
| --- | --- | --- |
| 0 | ok | every sentence passed and every Referee blocker is covered |
| 1 | partial | sentences were removed after repairs, or a blocker is not mentioned; see "Not supported" |
| 2 | needs answers | the inputs do not settle the spec, a file is unreadable, or Referee refused the data |
| 3 | error | the model call failed |

## Rules every sentence must pass

| Rule | Check |
| --- | --- |
| V1 | every cited ID exists in the ledger |
| V2 | every number equals a cited entry at the stated rounding |
| V3 | a number read from an image appears only in observations, flagged "from image" |
| V4 | a `supported` reason cites a `computed` entry; a hypothesis names its test |
| V5 | causal wording only when the verdict is clear or caution, the effect is readable, and the sentence cites a computed effect |
| V6 | approximate wording cannot carry a number |
| V7 | "ship" needs a clear or caution verdict, a significant adjusted p-value, and no breached guardrail (RES-004) |
| V8 | every Referee blocker is mentioned |

## Limits

- Analyst-IV does not depend on `analytics-lab`; a test enforces it.
- Slices 2 and 3 are not built.
- `--data` must already follow Referee's three-file contract (`referee/docs/data-contract.md`);
  a single wide CSV is not mapped yet.
