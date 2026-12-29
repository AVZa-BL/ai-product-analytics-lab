**What the live run, {{manual_task}}, needs from you.** {{manual_task}} is the one step that calls a model. It runs on synthetic files only: the test case "Tiny Kingdoms" with its own brief, three briefs written for the run and the case with a six-week retention table, {{runs_count}} runs in all. You, or an engineer beside you, type its commands in a bash shell on your own machine, as {{manual_task}} says (a key is never given to an agent on a hosted machine). Two things from you before the first call.

**First, a key, in the environment, never in a file.** The key is the one that slice 1's model layer reads, `ANTHROPIC_API_KEY` (slice 1 also accepts a login made with `ant auth login`). Example: the first line waits, so paste the key and press Enter (nothing is shown as you paste, and the key lives only as long as that shell window); the second checks that it is set without printing it:

```bash
{{key_commands}}
```

Expected output:

```text
{{key_set_output}}
```

Never put the key in a file, a command line, a commit, a chat message or this plan. A run without a key stops with exit status {{exit_model}} and the message ``no credentials found: run `ant auth login`, set ANTHROPIC_API_KEY, or use --replay``.

**Second, a spend limit, before the first call.** In the model provider's console (its website, where you manage the key), look for a page about spend limits, billing or usage limits of the organisation or project that owns the key, and set a limit that you are ready to lose in full: no estimate of the cost exists to size it by, so `20` in the currency of the console is only an example of the form of the answer. This plan has not looked at the console, so the names of its pages and fields, what it does at the limit and its prices are unchecked, and the plan gives no price. The limit is the only ceiling on cost: a run asks the model at most {{model_calls_max}} times (the premise and the draft: one call each and at most {{repairs_max}} repairs each; {{model_calls_no_brief}} at most without a brief), so {{runs_count}} runs ask at most {{runs_calls_max}} times; each answer is at most {{max_output_tokens}} tokens long; no number of tokens is counted anywhere in the package, so you read the cost from the console afterwards. The bound is on calls, not on requests: the provider's [SDK](#glossary-and-labels) may retry a call.

**The runs.** For each run {{manual_task}} types one command, one flag for each input of the case (`--model` names the model: here slice 1's default, `{{default_model}}`):

```text
{{run_command}}
```

When it wrote its files, its last message begins `status: ok; wrote diagnosis.md, diagnosis.json to` and names the `--out` folder, and the exit status is {{exit_ok}}; or `status: trimmed (N sentence(s) not supported); wrote ...` and {{exit_trimmed}}, when N sentences still failed a check after their repairs and are listed in the report. Exit status {{exit_model}} is a model call that failed; {{manual_task}} lists every other ending and what to do for each.

**What you read, record and decide.** From the provider's console: the cost and the number of requests of the runs, written down with the date. From the report of each run: the status, the calls, the repairs, and the sentences kept and dropped by problem code ({{manual_task}} gives a short script that prints them). Then you read the sentences: for each dropped one, whether the check was right to refuse it or a person would keep it (a false reject); for each kept one, whether it says more than the data support. All of it goes into the README of `analyst-iv-diagnose/`, by hand, in a new subsection under *What is not verified*, as Step 5 of {{manual_task}} shows; the engineer tells you when it is written. The plan sets no pass line and nothing is edited to improve a result: a word class that refused sentences you would keep, or let a wrong one through, becomes a new task with its own test. The design, the contract and this plan are removed in the commit that closes the live run (Step 6 of {{manual_task}}); until then they stay in the repository.
