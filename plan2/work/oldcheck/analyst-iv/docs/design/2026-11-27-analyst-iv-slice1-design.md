# Analyst's IV (Inner Voice), slice 1: experiment readout

Status: draft for review. Date: 2026-11-27.

## Goal

An agent that reads the messy inputs an analyst gets about an A/B test (a results CSV, a Word brief, a
dashboard screenshot, a written description) and returns **observations, reasons, conclusions and
recommendations** that a person can trust: every sentence cites evidence, every number is recomputed by
code, and a recommendation never contradicts what [Referee](../../../referee/README.md) found.

Slice 1 covers experiment readouts only. Slice 2 (metric-movement diagnosis) and slice 3 (tracking and
data-quality review) are separate specs that reuse the core built here.

## Decisions already made (with the user)

| Decision | Choice |
| --- | --- |
| Scope | Three slices, each complete, built in order 1, 2, 3. This spec is slice 1. |
| Architecture | Model drafts, code verifies. Not a free tool loop, not a fixed template pipeline. |
| Model role | The model **writes** the prose; deterministic code **verifies** every sentence. |
| Independence | Analyst's IV (folder `analyst-iv`, package `analyst_iv`) is a new project folder. It reuses Referee (a sibling) and **must not depend on `analytics-lab`**, which is expected to be deprecated. |

## Independence rule

- No import from `analytics_lab`, no read of its files (DuckDB, metric docs, templates, text-to-SQL guard).
- Test and example data comes from Referee's own committed fixtures (`referee/tests/data/`) and from
  synthetic files written inside `analyst-iv/`.
- Metric definitions come from the user's input (spec, brief) and from Referee's built-in metrics, never
  from the lab's catalogue.
- Referee is installed from its folder, as Specwright does: `pip install -e ../referee -e .`.
- Anything useful in the lab that later slices need (for example the read-only SQL guard) is **copied
  with a test**, not imported. That is a slice 2 decision.

## Pipeline

```
inputs ─► read ─► evidence ledger ─► map to Referee ─► run Referee ─► draft ─► verify ─► report
                       ▲                                              ▲            │
                       └───────── computed entries (Referee) ─────────┘            │
                                                         failed sentences, as text ┘ (at most 2 repairs)
```

1. **Read.** One reader per type. Each returns typed facts with a source and a trust level.
   - CSV / JSON: parsed directly. Trust `parsed`.
   - Word (`.docx`): paragraphs and tables. Trust `parsed`.
   - Image: the model reads it. Trust `read-from-image`, the lowest. A number that exists only in an
     image can be reported but can never support a recommendation.
2. **Evidence ledger.** Every fact gets an ID (`E1`, `E2`, ...) with value, unit, source (file plus
   row/cell/region) and trust. Referee's findings and recomputed statistics join the ledger as `computed`.
3. **Map.** The model proposes how the inputs map to Referee's spec (arms, allocation, primary metric,
   guardrails, window) and to its CSV data contract (`referee/docs/data-contract.md`). The mapping is
   printed in the report. If a required field is missing, ambiguous, or only in an image, the run stops
   with a question; nothing is guessed. (Same four evidence kinds as Specwright: document, inferred,
   missing, ambiguous.)
4. **Run Referee.** `review-design` and `review-results`. If the verdict is **invalid** (for example a
   sample-ratio mismatch or exposure after purchase), the report states the problem and **reports no
   effect size**.
5. **Draft.** The model writes the report from the ledger only.
6. **Verify.** Deterministic checks (below). Failed sentences go back once or twice with the reason, then
   are dropped and listed.
7. **Report.** Markdown and JSON; the JSON carries the ledger and the verification result.

## Report structure

Four sections, in this order. Each item is one sentence with `cites: [E..]`.

| Section | Content | Evidence rule |
| --- | --- | --- |
| Observations | What the data shows: counts, rates, differences, intervals | Every number must match a ledger entry |
| Reasons | Why the data looks this way | Labelled `supported` (cites computed evidence) or `hypothesis` (says what would test it) |
| Conclusions | What can be concluded about the experiment | Only as strong as the Referee verdict allows |
| Recommendations | What to do next (ship, hold, rerun, fix tracking) | Must be consistent with the Referee verdict |

## Verification rules (code, not model)

| # | Rule | Rejects |
| --- | --- | --- |
| V1 | Every cited ID exists in the ledger | invented evidence |
| V2 | Every number in a sentence equals a cited entry at the stated rounding | wrong or drifting numbers |
| V3 | A number from a `read-from-image` entry may appear only in observations, flagged "from image" | image-only numbers used as proof |
| V4 | A `supported` reason must cite at least one `computed` entry | reasons presented as facts without a test |
| V5 | Causal wording ("caused", "drove", "because of the variant") only if Referee's verdict is valid and the entry comes from a randomised comparison | causal claims from invalid or observational data |
| V6 | Approximate wording cannot carry a number ("about 5%" quoted as 5.0%) | rounding laundering |
| V7 | A "ship" recommendation requires verdict valid, primary metric significant under Referee's rules, and no breached guardrail | recommending against Referee |
| V8 | Every Referee blocker finding must be mentioned in the report | omitting bad news |

## Components

| Module | Responsibility | Depends on |
| --- | --- | --- |
| `readers/csv.py`, `readers/docx.py`, `readers/image.py` | files to typed facts | stdlib, `python-docx`, model (image only) |
| `ledger.py` | evidence entries, IDs, trust levels | none |
| `mapping.py` | model proposal to Referee spec and data folder, with missing/ambiguous handling | `ledger`, `proposers` |
| `referee_bridge.py` | builds the Referee spec, runs it, turns findings into ledger entries | `referee` |
| `proposers.py` | real model call and offline replay, one interface | `anthropic` (optional) |
| `draft.py` | prompt and structured output for the report | `ledger`, `proposers` |
| `verify.py` | rules V1 to V8 | `ledger` |
| `report.py` | Markdown and JSON output | none |
| `cli.py` | `analyst-iv readout --inputs ... --out ...` | all |

Each module can be understood and tested alone. The proposer interface (`propose(request, feedback)`)
is the one Specwright already uses, copied rather than imported, so the two projects stay independent.

## Error handling

- A file that cannot be read: refuse with the file and reason; do not continue with partial inputs.
- A mapping gap: stop and ask, listing each question.
- Referee refuses the data (contract violation): report every violation Referee lists; no draft.
- The model call fails or returns invalid structure: refuse; never fall back to unverified text.
- Verification still failing after two repairs: drop the sentences, list them under "Not supported".

## Testing

Per the repository rule, a test must guard behaviour.

- **Verifier (V1 to V8):** one parametrized test per rule family with a passing and a failing case; a
  mutation check (change a number, drop a citation, flip a verdict) shows each is caught.
- **Readers:** one fixture per type, including a malformed one.
- **Referee bridge:** the committed `hybrid_offer_page_5000` fixture produces the known planted findings
  (sample-ratio mismatch, exposure after purchase, config change, cohort difference) and the report says
  "invalid" and gives no effect.
- **End to end, offline:** fake model replies from recorded replays, as in Specwright.
- **Live run:** once, on synthetic briefs, with the result written honestly in the README.
- **Independence:** a test that fails if any file in `analyst-iv/` mentions `analytics_lab`.

## Out of scope for slice 1

Slices 2 and 3; a UI; Google Sheets or other connectors; real or production data; Bayesian or sequential
analysis beyond what Referee already provides; images as the only source of results.

## Decisions on the review questions (2026-11-27)

1. Name: **Analyst's IV** (Inner Voice); slug `analyst-iv`, package `analyst_iv`.
2. Image-only numbers appear only as flagged observations, never in calculations or conclusions.
3. CI: a job modelled on the Specwright job, added in the same change as the first code.
