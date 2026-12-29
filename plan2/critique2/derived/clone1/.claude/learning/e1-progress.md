# E1 — text-to-SQL eval, part 1: question set with verified gold SQL

Started: 2026-11-12. Tutor brief: `.claude/commands/learn-e1.md`.

## Checklist

- [x] 0 — check the kit (pytest + ruff clean) — 2026-11-13: 13 passed, ruff clean
- [ ] 1 — the guard, in four parts (a-d, one check question each)
- [ ] 2 — baseline run (three example cases pass; `os.chdir` explained)
- [ ] 3 — choose the questions (10-20 cases in yaml, `gold_sql: TODO`)
- [ ] 4 — gold SQL, one case at a time (validator `--only` every 3 cases)
- [ ] 5 — validate and fingerprint (`reports/text2sql/gold_results.json`, exit 0)
- [ ] 6 — close (ruff, pytest, git status; commit only on "commit")

## Answers and findings

(filled in as we go)

## Sessions

(start/end time, what got done, hours to log on the Kanban card)
