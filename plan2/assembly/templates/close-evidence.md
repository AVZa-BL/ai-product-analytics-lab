## Verification evidence

What was checked while the plan was built, and what each check can and cannot show. Every figure here is counted from the records of the build when this document is made. The build notes and the planning record are kept outside the repository and are not part of this plan; the figures taken from them (the counts of the reviews, which tasks were tried on the earlier base, the answers that the owner recorded) cannot be re-checked from it. The checks that were not made are listed under [*What is not verified*](#what-is-not-verified).

### The plan and its suite

The {{tasks_built}} built tasks add {{source_files}} modules ({{source_lines}} lines) and {{test_py_files}} test files ({{test_py_lines}} lines), with {{test_data_files}} data files for the tests. The suite collects {{tests_collected}} tests. The remaining task, {{manual_task}}, is manual and builds nothing: it is the live run.

{{gate_text}}

### Red and green runs

Each task states its tests first and runs them before its code exists (a {{gl_red_run}}, which must fail) and again after it (a green run, which must pass); the replay tool compares the recorded output of both. The records of the build confirm the red run for {{red_tasks}} of the {{tasks_built}} built tasks and the green run for {{green_tasks}}. {{red_exception}} The linter reported nothing for {{ruff_tasks}} tasks, and the check that the files quoted in a section equal the files of the built tree found no difference for {{quote_tasks}}.

These runs show that a test can fail and that, with the code, it passes. They do not show that a test asks the right question; the mutation check below is the evidence for that.

### Example sentences

A rule row of the contract has a Pass and a Fail sentence, and one test types each as the contract does and runs it through the checks (an {{gl_example_sentence}}). At {{cut_task}}, the cut line, the test passes {{cut_examples}} example sentences; at {{last_example_task}} and after it, {{examples_final}}. The contract states {{examples_contract}}; {{q_examples}} says why the plan counts {{examples_final}}. The rule data files hold {{rules_rows}} rows ({{rules_pass}} Pass, {{rules_fail}} Fail), of which {{rules_battery}} are the battery. The rows are the contract's example sentences, the battery of contract 8.7 and one row for each rule that no example reaches.

Passing these sentences shows that the checks give the contract's verdicts on the contract's own examples. It does not show how the checks treat the free sentences that a model writes; no model was run (see [*What is not verified*](#what-is-not-verified)).

### Reviews made while building

While the plan was built, ranges of finished tasks were read by agents (language models, not people), each range through several lenses, with one reviewer for each lens and a second reader, a skeptic, who tried to refute every finding. Findings that survived were checked against the code, and the confirmed ones were fixed, cut or left on purpose. The counts are those of the build notes.

{{review_table}}

{{review_text}}

### Replays

{{replay_text}}

A replay types the files and commands of the document, and nothing else, into a fresh copy of the repository, and compares the output of each command with the quoted output. It shows that the document can be followed as written, that the suite passes at the end and that nothing is left uncommitted. It does not show that a model's answers to the prompts are good.
