## Architecture

A run reads its files (all or nothing), asks the model for the premise (only when a brief is given), computes the entries of the evidence ledger, lets the gates decide what may be said, asks the model to draft the sections from the ledger and the gate statement alone, checks every sentence with the {{checks_total}} checks (a sentence that fails goes back with its reasons at most {{repairs_max}} times, then is dropped and listed by code and place), and writes `diagnosis.md` and `diagnosis.json` (design 5). The package is {{source_files}} modules in `src/analyst_iv_diagnose/` ({{source_lines}} lines); each line below is the first paragraph of the module's own docstring, grouped by the part of the run it belongs to.

{{module_tables}}

**What it takes from slice 1.** {{slice1_text}}

## Tech stack

{{stack_text}}
