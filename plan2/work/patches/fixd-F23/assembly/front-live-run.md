**The live run, {{manual_task}}.** The one step that calls a model: {{runs_count}} runs on synthetic files. You, or an engineer beside you, type its commands in a bash shell on your own machine ({{manual_task}} says how to open one); a key is never given to an agent on a hosted machine. Two things from you before the first call.

**A key, in the shell and in no file.** The first line waits: paste the key and press Enter (nothing is shown). The second prints a line that says a key is set, not the key:

```bash
{{key_commands}}
```

Expected output:

```text
{{key_set_output}}
```

**A spend limit, before the first call.** In the model provider's console look for a page about spend or usage limits of the organisation or project that owns the key, and set a limit you are ready to lose in full (`20` in the console's currency is only the form of the answer). The console was not looked at: its page names, its behaviour at the limit and its prices are unchecked, and the plan gives no price. The limit is the only ceiling on cost. A run asks the model at most {{model_calls_max}} times (the premise and the draft, one call each and at most {{repairs_max}} repairs each), so {{runs_count}} runs ask at most {{runs_calls_max}} times. Each draft call carries the whole {{ledger_link}}: for the case's files about {{ledger_characters}} characters in about {{ledger_entries}} entries, for the six-week input about {{ledger_six_characters}} (the limit is {{ledger_limit}}). Tokens and cost were not measured: read the cost from the console afterwards. You then read the kept and dropped sentences, and the engineer writes the results into the README by hand ({{manual_task}} lists the steps).
