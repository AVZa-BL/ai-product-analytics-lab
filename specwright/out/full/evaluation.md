# Specwright evaluation (live)

Specwright 0.1.0; model claude-opus-5-5. The references are written by an agent: agreement with them is not accuracy on real plans.

- cases: 7 (7 with a reference)
- status as expected: 7 of 7
- quotes not found after the repairs: 0
- values agreeing with the reference: 160 of 162
- gaps left as gaps: 4 of 4; values invented for a gap: 0
- repairs used: 6; tokens: 76,133 in, 56,138 out

| case | status | repairs | agreed | gaps kept | invented |
| --- | --- | --- | --- | --- | --- |
| 01-shop-banner | ok (expected ok) | 1 | 25/25 | 0/0 | 0 |
| 02-infeasible-niche-event | infeasible (expected infeasible) | 1 | 20/21 | 0/0 | 0 |
| 03-missing-baseline | needs_answers (expected needs_answers) | 0 | 19/19 | 1/1 | 0 |
| 04-ambiguous-numbers | needs_answers (expected needs_answers) | 1 | 16/16 | 3/3 | 0 |
| 05-buried-in-design-doc | ok (expected ok) | 1 | 26/26 | 0/0 | 0 |
| 06-three-arms-guardrails | ok (expected ok) | 1 | 35/35 | 0/0 | 0 |
| 08-stated-size-differs | ok (expected ok) | 1 | 19/20 | 0/0 | 0 |
