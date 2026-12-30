## For the owner

Words you do not know are in the [glossary](#glossary-and-labels). "The design" and "the contract" are the two documents this plan builds from; a number after either is one of its sections.

**What is built.** Analyst's IV Diagnose, slice 2, as the plan quotes it: 45 source files with 16,377 lines, 77 test files with 29,747 lines that collect 4,486 test cases (a case is one row of a test) and 23 test data files, written test-first in every task but 2 (their sections say why). One command, `analyst-iv-diagnose diagnose`, with one flag for each input and an output folder, writes `diagnosis.md` and `diagnosis.json`. A model writes every section; code recomputes every figure and checks every sentence. The tests run the 164 example sentences the plan finds in the contract (it states 165, [Q1](#q1-which-count-of-example-sentences-is-the-contracts-own-165-or-164)) and its 9 battery rows.

**Not in the repository yet.** An executor (an engineer or an agent) applies T00 to T37, one commit each, then T38, the live run; reviewing the commits is an engineer's job, not yours. The plan builds on slice 1 as it stands on main at commit `07c17df`; branch from `origin/main`, which holds it ([Environment](#environment), *Base*, has the check).

**How it was checked.** On the finished tree, `python -m pytest -q` passed 4,481 tests in 150 seconds and `ruff check src tests` was clean: once, on one machine. The last quote of every file is compared with the file of that tree when the plan is assembled; the 114 quotes of a file that a later task quotes again or deletes are not. 3,918 deliberate changes to the code were tried against the tests of each task and 3,828 were refused by at least one test; 2,245 of them, those of the first tasks, were tried on an earlier, larger base, only some again on this tree; the others when their own task was built, and later tasks changed some of those files ([*Verification evidence*](#verification-evidence)).

**What you decided.** Your 12 decisions of design 2 stand, and the plan builds each as the design states it.

**Questions for you.** [*Decisions for the owner*](#decisions-for-the-owner) holds 40 questions: 29 open, 6 defaults you may veto, 4 answered by you, 1 closed by a count. Each lists options, a recommendation and what is built until you decide. [Q18](#q18-is-the-smallest-p-printed-half-up-everywhere) is withdrawn, not counted. For 19 the plan builds an option other than the recommended one: [Q3](#q3-does-the-owner-accept-the-readings-of-d5-d19-and-d10-that-the-fix-runs-added), [Q4](#q4-are-the-d10-and-d19-words-that-no-code-reads-to-be-built), [Q5](#q5-do-the-lifecycle-words-stay-free-in-a-sentence-that-cites-retention-only), [Q6](#q6-do-the-closed-word-lists-stay-closed), [Q7](#q7-is-a-fits-move-floor-decided-on-the-printed-percent-or-on-the-exact-change), [Q11](#q11-should-a-column-or-a-value-named-other-total-or-crossed-be-refused), [Q12](#q12-must-kind-acts-be-tied-to-the-action-product_action), [Q16](#q16-how-should-the-retention-reader-and-the-retention-range-treat-what-the-contract-does-not-list), [Q17](#q17-if-the-plan-stops-at-the-cut-line-should-the-report-list-every-rule-as-verified), [Q20](#q20-should-a-run-check-that---out-can-be-written-before-the-paid-calls), [Q31](#q31-should-advice-written-outside-a-free-text-action-revert-roll-back-should-be-refused), [Q32](#q32-should-the-code-read-which-figure-plays-which-role-in-a-sentence), [Q33](#q33-what-should-happen-to-the-header-key-retentionkind-which-changes-nothing), [Q34](#q34-should-a-pp-entry-be-quoted-as-points-or-as-the-fraction-it-holds), [Q35](#q35-should-a-day-with-no-denominator-in-a-rate-series-withhold-the-headlines-range-silently), [Q37](#q37-are-the-closing-lists-of-the-limits-of-each-task-and-of-the-mutation-evidence-kept), [Q38](#q38-what-should-a-failed-live-run-leave-for-the-owner-to-record), [Q40](#q40-how-should-a-run-treat-a-segment-a-column-or-a-log-scope-that-two-inputs-spell-in-different-letter-case), [Q41](#q41-may-the-name-of-an-event-that-holds-a-word-of-another-class-be-written-in-the-sentence-that-must-begin-with-it).

**What is not in the plan.** A semantic layer, read-only SQL, Excel and the rest of what design 14 lists as out of scope.

**The cut line.** After T25 (step 4), the first 26 tasks, the work can stop with a complete tool: a verified diagnosis for additive and ratio metrics with next checks. It has no change log, no lifecycle of players, no retention and no product action (design 12); the 12 build tasks after the line add them, and the live run follows. At the line 64 of the 164 [example sentences](#glossary-and-labels) ([Q1](#q1-which-count-of-example-sentences-is-the-contracts-own-165-or-164)) and 1 of the 9 battery rows pass. The rules D10, D13 and D19 (D13 in part) have no code at the line, yet the report lists D1 to D19 as verified ([Q17](#q17-if-the-plan-stops-at-the-cut-line-should-the-report-list-every-rule-as-verified)): for a ratio metric, nothing yet checks a sentence about its mix or rate effect. Design 12 notes that your answers in rows 3, 4 and 8 of design 2 stay unbuilt if the plan stops there.

**Biggest unverified items** (the full list is [*What is not verified*](#what-is-not-verified)):

- **No model has been called.** The tests use saved replays and stand-ins: how a real model writes on these inputs, how often its sentences pass the checks and how many repairs a run needs are unknown until the live run.
- **No real data.** Every file is synthetic: the usual-range check, its parameters and the shapes of real exports are untried on your metrics.
- **The word lists have never met a model.** How often the 17 [word classes](#glossary-and-labels) refuse a sentence that a person would keep is unmeasured, and a paraphrase, or an inflected or hedged form of a listed word, passes ([Q6](#q6-do-the-closed-word-lists-stay-closed)).
- **The product-action [gate](#glossary-and-labels) protects less than it looks.** A product action that passes is still a test to run, never a finding about cause. Free text remains: an investigation's observation, a free-text action's first clause.
- **Built and run on Linux with Python 3.12.3 only.** The CI job has never run on GitHub.
- **No replay of the whole plan, as it stands, is recorded.** It was replayed in parts ([*Replays*](#replays) says what each covered), and nothing shows that all of it, typed in order into a fresh copy of the repository, gives the same result.

**The live run, T38.** The one step that calls a model: 5 runs on synthetic files. You, or an engineer beside you, type its commands in a bash shell on your own machine (T38 says how to open one); a key is never given to an agent on a hosted machine. Two things from you before the first call.

**A key, in the shell and in no file.** The first line waits: paste the key and press Enter (nothing is shown). The second prints a line that says a key is set, not the key:

```bash
read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY
test -n "$ANTHROPIC_API_KEY" && echo "a key is set in this shell"
```

Expected output:

```text
a key is set in this shell
```

**A spend limit, before the first call.** In the model provider's console look for a page about spend or usage limits of the organisation or project that owns the key, and set a limit you are ready to lose in full (`20` in the console's currency is only the form of the answer). The console was not looked at: its page names, its behaviour at the limit and its prices are unchecked. The limit is the only ceiling on cost. A run asks the model at most 6 times (the premise and the draft, one call each and at most 2 repairs each), so 5 runs ask at most 30 times. Each draft call carries the whole [ledger](#glossary-and-labels): for the case's files about 70,000 characters in about 360 entries, for the six-week input about 85,000 (the limit is 400,000). Tokens and cost were not measured: read the cost from the console afterwards. You then read the kept and dropped sentences, and the engineer writes the results into the README by hand (T38 lists the steps).
