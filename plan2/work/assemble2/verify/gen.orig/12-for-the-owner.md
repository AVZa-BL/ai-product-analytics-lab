## For the owner

Words you do not know are in the [glossary](#glossary-and-labels). "The design" and "the contract" are the two documents this plan builds from (linked under the title); a number after "design" or "contract" in this box is a section of one of them.

**What is built.** Analyst's IV Diagnose, slice 2, as the plan quotes it: 45 source files with 15,912 lines, 78 test files with 28,643 lines that collect 4,210 test cases (a case is one row of a test) and 23 test data files, written test-first in every task but T00 and T37 (the executor's notes say why). One command, `analyst-iv-diagnose diagnose`, with one flag for each input and an output folder: it writes `diagnosis.md` and `diagnosis.json`. A model writes every section; code recomputes every figure and checks every sentence. The tests run the contract's 164 example sentences and its 9 battery rows through the checks, each against the verdict that the contract gives.

**Not in the repository yet.** An executor (an engineer or an agent) applies T00 to T37, one commit each, then T38, the live run; reviewing the commits is an engineer's job, not yours. The plan builds on slice 1 as it stands on main (see [Environment](#environment), *Base*); if slice 1 changes, the files adapted from its plan tree may need re-basing by hand.

**How it was checked.** On the finished tree, `python -m pytest -q` passed 4,210 tests in 177 seconds and `ruff check src tests` was clean: once, on one machine. Every quoted file is compared with the file of that tree when the plan is assembled, and the quoted outputs are the real outputs of the commands, with paths and durations normalised. 3,709 deliberate changes to the code were tried by the authors of each task against its tests and 3,622 were refused by at least one test; 2,245 of them, those of T00 to T17, were tried on an earlier, larger base and only some were tried again on this tree ([*Verification evidence*](#verification-evidence)).

**Your answers** (design 2: the cells are the design's words; row 6 stops before the cost that the design tells, which it lists in full):

| Question (design 2) | Decided |
| --- | --- |
| 1. Input | Files first (2a). Read-only SQL later, as a separate step (2b). |
| 2. Depth | **Where it moved**: code decomposes the change by the dimensions given (segment contributions, rate against mix for ratio metrics, funnel steps); with enough history, a check whether the move is within normal variation; why-candidates only as hypotheses with the check that would test them; no causal wording. |
| 3. Metric kinds | Additive, ratio and retention with cohorts. Read as: retention can also be what moved (`headline: retention`; default 1); **relations, the contrast, the gate and product actions exist only for an additive headline on 7-day windows** (default 10). |
| 4. Size of version 1 | Core, a change log and lifecycle accounting of players (the largest of the three offered). Read as: **the change log is read for every metric kind** (printed by date, checked for definition and tracking changes), its relations, contrast and gate for an additive headline on 7-day windows only (default 10). |
| 5. Package | A separate package: folder `analyst-iv-diagnose`, package `analyst_iv_diagnose`, using `analyst_iv` (slice 1) as a library. |
| 6. Reuse path | **Adapt what slice 1 on main does not have** (section 3): slice 1 stays untouched, and only its module `proposers` and its `__version__` are imported (9 names); a file taken from slice 1's plan tree is written whole into this package and its first lines name the origin and what is kept; no file is copied from main. |
| 7. Who writes | **The model writes every section**, verified by code; code also prints tables (splits, flags, limits). No section is rendered from templates in place of model sentences. |
| 8. Recommendations | Next checks and product actions, only behind the gate and never as the consequence of a cause. **Round 4:** typed tests (`run_check`, observation line written by code) and, in addition, **free-text actions in the model's own words**, allowed when the gate holds and checked by the gate, the cites, the frames and the word lists only; a person reads every Recommendation (section 15). |
| 9. Plan shape | One plan for everything, with a cut line (section 12). |
| 10. Export form (round 4) | A strict file contract for version 1: long-form CSVs, ISO periods, a header block; no model mapping; the cost falls on the analyst who prepares the files. |
| 11. Lifecycle basis (round 4) | A day against the same weekday a week earlier, or weekly distinct players; not offered on a week-over-week mean (the report says why); summing the seven day pairs is a later addition. |
| 12. Product-action gate (round 5) | **Kept as designed** (the owner said "keep gate"): condition 7 asks, for every rival the data do not rule out, for a sentence recommending its reading, and does not read the cause; the stricter variant, closed while the rival fits, is declined (section 15). |

**Questions for you** ([*Decisions for the owner*](#decisions-for-the-owner)): 30 in all, 21 open, 5 answered by you and 4 taken as a default that you may veto. While a question is open the plan runs on the recommended option; the options and what each costs are under its heading.

| Question | In short | The plan runs on |
| --- | --- | --- |
| [Q1](#q1-which-count-of-example-sentences-is-the-contracts-own-165-or-164) | The contract says 165 example sentences are run; the plan finds 164 in its tables and builds 164. | Count 164 and correct the contract |
| [Q2](#q2-may-a-sentence-say-k-of-m-looks-exceeded-without-a-range-entry) | Rule D19 lets the phrase stand on the looks entries alone; rule D8 asks for the range entry as well. | D19 wins for this phrase (as built) |
| [Q3](#q3-does-the-owner-accept-the-readings-of-d19-and-d10-that-the-fix-run-added) | The [fix run](#glossary-and-labels) made the retention and mix-and-rate rules stricter than the contract's text; each stricter reading is built and tested, and the options below name them. | Accept all and revise the contract (as built) |
| [Q4](#q4-are-the-d10-and-d19-words-that-no-code-reads-to-be-built) | `behaviour`, `within <segment>`, `install` and `cohort` appear in rules D10 and D19 and no check reads them. | Build them after the live run |
| [Q5](#q5-do-the-lifecycle-words-stay-free-in-a-sentence-that-cites-retention-only) | The contract refuses the lifecycle words in sentences about retention; the plan refuses them only beside a lifecycle entry. | Apply the words to every sentence that cites retention or lifecycle entries |
| [Q6](#q6-do-the-closed-word-lists-stay-closed) | The word lists are closed by design; the reviews found classes of wording that pass them. | Keep the lists closed and add the known classes to the contract's list of known passes (as built) |
| [Q7](#q7-is-a-fits-move-floor-decided-on-the-printed-percent-or-on-the-exact-change) | The installs fit decides the move floor on the printed percent; the new-players fit decides it on the exact counts. | Decide both on the exact change |
| [Q8](#q8-what-should-a-run-do-when-the-header-names-no-retention-ages-and-the-file-holds-fewer-than-the-default-ages) | The default ages are 1, 7 and 30; a file that holds fewer is refused with a message that names the missing age. | Refuse and name the age (as built) |
| [Q9](#q9-which-limits-do-the-readers-keep-the-segment-values-of-a-retention-table-and-what-the-word-reader-leaves-unread) | A retention table may hold at most 60 segment values; the Word reader reads text and tables only. | Keep both limits as built |
| [Q10](#q10-should-a-readers-error-repeat-the-whole-of-a-hostile-cell) | A reader's problem line prints the value of the cell it refuses, whatever its length. | Print the cell whole (as built) |
| [Q11](#q11-should-a-column-or-a-value-named-other-total-or-crossed-be-refused) | A segment column or value with one of these names is read as the report's own label. | Refuse such a name at the door |
| [Q12](#q12-must-kind-acts-be-tied-to-the-action-product_action) | The contract gives the action `product_action` the kind `acts`; no check enforces the tie. | Refuse both mismatches |
| [Q13](#q13-is-a-marker-refused-in-every-clause-of-a-free-text-action-or-in-the-first-only) | The plan refuses the 32 relative and purpose markers of a free-text action in every clause; the contract names the first clause. | Every clause (as built) |
| [Q14](#q14-which-refusals-does-the-players-file-get) | The reader and the tie-out refuse two things that the contract does not list. | Keep both refusals (as built) |
| [Q15](#q15-which-refusals-does-the-change-log-reader-get-and-how-is-an-event-named) | The reader refuses a bar in a log text or scope, and an event's name is the text before its first colon. | Accept both and list them in the contract (as built) |
| [Q16](#q16-how-should-the-retention-reader-and-the-retention-range-treat-what-the-contract-does-not-list) | The reader refuses a count above its cohort and mixed cohort grains; too short a history raises an error that T34 turns into a blocker. | Return `cannot_be_judged` for fewer than two windows instead of raising |
| [Q17](#q17-if-the-plan-stops-at-the-cut-line-should-the-report-list-every-rule-as-verified) | At the cut line `diagnosis.json` lists D1 to D19 as verified although D10, part of D13 and D19 have no code yet. | List only the rules that have code, and add the rest as they are built |
| [Q18](#q18-is-the-smallest-p-printed-half-up-everywhere) | `p_min` prints with four decimals, rounded half to even, in every place that prints it; the ledger entry rounds half up. | Print half up in every place |
| [Q19](#q19-are-3-gate-seeds-kept-in-the-suite) | The order rule of the product-action gate is tested on 3 seeds of generated data; one seed would cost less time. | Keep 3 seeds (as built) |
| [Q20](#q20-is-the-ledger-slice-2s-own-or-does-it-subclass-the-ledger-of-slice-1-on-main) | The plan builds its own ledger module; subclassing main's `Entry` and `Ledger` is the literal reading of "use main's ledger" and costs a tenth import. | Slice 2 owns its ledger (as built) |
| [Q21](#q21-should-a-run-check-that---out-can-be-written-before-the-paid-calls) | A folder that cannot be written is found only after the model has been called. | Check the folder before the first call |

**What is not in the plan.** A semantic layer (named metric and dimension definitions in place of the header's keys; your note of 2026-12-02, not designed here), read-only SQL (slice 2b, a separate step) and Excel, and everything else that design 14 lists as out of scope. The plan builds design 12 from its first build step to its last and nothing after it.

**The cut line.** After T25 (step 4), the first 26 tasks, the work can stop with a complete tool: a verified diagnosis for additive and ratio metrics with next checks. It has no change log, no lifecycle of players, no retention and no product action (design 12); the 13 tasks after the line add them, and the live run. At the line 65 of the contract's 164 example sentences and 1 of its 9 battery rows pass, and the tasks before it are about 75% of the plan's estimated source lines (an estimate made while planning, not a measurement). Design 12 notes that your answers in rows 3, 4 and 8 above stay unbuilt if the plan stops at the line.

**Biggest unverified items** (the full list is [*What is not verified*](#what-is-not-verified), and each task's own limits follow it):

- **No model has been called.** Every model answer in the tests is a saved replay or a stand-in made for the test, and the tests can reach neither a network nor a key. How a real model writes on these inputs, how often its sentences pass the checks and how many repairs a run needs are unknown until the live run; slice 1's live call, which this package inherits, has not been run either (design 15).
- **No real data.** Every file is synthetic (the case "Tiny Kingdoms"). The behaviour of the usual-range check on your metrics is unknown, its parameters are proposals tested on planted inputs only, and the shapes of real exports (lag, definitions, crossed dimensions) are guesses (design 15).
- **The word lists have never met a model.** How often the 17 word classes refuse a sentence that a person would keep is unmeasured, and a paraphrase that uses no listed word passes (contract 8.7 asserts two such sentences, and 8.8 lists the classes that still pass). A person reads every model-written section: code guarantees the figures, the cites, the bindings and the listed words only.
- **The product-action gate protects less than it looks.** Condition 7 does not read the cause: it asks, for every rival the data do not rule out, for a sentence that recommends reading that rival, so a product action that passes the gate is still a test to run and never a finding about cause (design 15).
- **Built and run on Linux with Python 3.12.3 only.** The CI job has never run on GitHub: its patch was applied to a copy of main's workflow file and the result parsed as YAML, and nothing was run on another platform.
- **No replay of the whole plan, as it stands, is recorded.** The plan was replayed in parts while it was built ([*Replays*](#replays) says what each covered and whether the text has changed since), and nothing here shows that the whole plan, typed into a fresh copy of the repository in order, gives the same result.

**What the live run, T38, needs from you.** T38 is the one step that calls a model. It runs on synthetic files only: the test case "Tiny Kingdoms" with its own brief, three briefs written for the run and the case with a six-week retention table, 5 runs in all. You, or an engineer beside you, type its commands in a bash shell on your own machine, as T38 says (a key is never given to an agent on a hosted machine). Two things from you before the first call.

**First, a key, in the environment, never in a file.** The key is the one that slice 1's model layer reads, `ANTHROPIC_API_KEY` (slice 1 also accepts a login made with `ant auth login`). Example: the first line waits, so paste the key and press Enter (nothing is shown as you paste, and the key lives only as long as that shell window); the second checks that it is set without printing it:

```bash
read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY
test -n "$ANTHROPIC_API_KEY" && echo "a key is set in this shell"
```

Expected output:

```text
a key is set in this shell
```

Never put the key in a file, a command line, a commit, a chat message or this plan. A run without a key stops with exit status 4 and the message ``no credentials found: run `ant auth login`, set ANTHROPIC_API_KEY, or use --replay``.

**Second, a spend limit, before the first call.** In the model provider's console (its website, where you manage the key), look for a page about spend limits, billing or usage limits of the organisation or project that owns the key, and set a limit that you are ready to lose in full: no estimate of the cost exists to size it by, so `20` in the currency of the console is only an example of the form of the answer. This plan has not looked at the console, so the names of its pages and fields, what it does at the limit and its prices are unchecked, and the plan gives no price. The limit is the only ceiling on cost: a run asks the model at most 6 times (the premise and the draft: one call each and at most 2 repairs each; 3 at most without a brief), so 5 runs ask at most 30 times; each answer is at most 32,000 tokens long; no number of tokens is counted anywhere in the package, so you read the cost from the console afterwards. The bound is on calls, not on requests: the provider's [SDK](#glossary-and-labels) may retry a call.

**The runs.** For each run T38 types one command, one flag for each input of the case (`--model` names the model: here slice 1's default, `claude-opus-5-5`):

```text
analyst-iv-diagnose diagnose --header header.md --brief brief.md --breakdown breakdown.csv --changelog changelog.csv --players players.csv --retention retention.csv --model claude-opus-5-5 --out out/
```

When it wrote its files, its last message begins `status: ok; wrote diagnosis.md, diagnosis.json to` and names the `--out` folder, and the exit status is 0; or `status: trimmed (N sentence(s) not supported); wrote ...` and 1, when N sentences still failed a check after their repairs and are listed in the report. Exit status 4 is a model call that failed; T38 lists every other ending and what to do for each.

**What you read, record and decide.** From the provider's console: the cost and the number of requests of the runs, written down with the date. From the report of each run: the status, the calls, the repairs, and the sentences kept and dropped by problem code (T38 gives a short script that prints them). Then you read the sentences: for each dropped one, whether the check was right to refuse it or a person would keep it (a false reject); for each kept one, whether it says more than the data support. All of it goes into the README of `analyst-iv-diagnose/`, by hand, in a new subsection under *What is not verified*, as Step 5 of T38 shows; the engineer tells you when it is written. The plan sets no pass line and nothing is edited to improve a result: a word class that refused sentences you would keep, or let a wrong one through, becomes a new task with its own test. The design, the contract and this plan are removed in the commit that closes the live run (Step 6 of T38); until then they stay in the repository.
