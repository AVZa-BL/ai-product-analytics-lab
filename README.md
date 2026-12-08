# slice2-build-backup: not for merge

Backup of an **unfinished** build, taken on 2026-12-08. Safe to delete once the slice 2 plan is pushed. The branch has
one commit and no history in common with any other branch; CI does not run on it.

- **What:** the scratch workspace (`plan2/`) of the replayable plan for slice 2 (`analyst-iv-diagnose`): 18 of 39 tasks
  (T00 to T17) built and replayed clean; T18 and T31 were interrupted (see `work/PAUSED.md` inside).
- **File:** `slice2-build-2026-12-08.tar.gz`, 1,248 files, 7,406,298 bytes.
- **sha256:** `2c394b94199d4efb53e804c5209305c62cc789c62dbf51c242c79eeddb915921`
- **Note:** on 2026-12-08 another session pushed a different plan to the same path on `main-88v6ax` (commit 2f41465,
  33 tasks, no inline code). Reconcile before pushing the replayable plan.

## Restore (the steps are not rehearsed as of this commit)

The scripts hardcode the scratch path of the session that built them, so extract to the same absolute path:
`/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2`.
In any other place, first rewrite that prefix (`grep -rlI '<old prefix>' . | xargs sed -i 's#<old prefix>#<new prefix>#g'`).

```bash
git fetch origin slice2-build-backup && git show FETCH_HEAD:slice2-build-2026-12-08.tar.gz > x.tgz
sha256sum x.tgz                                   # must equal the value above
mkdir plan2 && tar -xzf x.tgz -C plan2 && cd plan2
for f in analytics-lab/docs/ai-audit/subscription/trial_to_paid_diagnostic.md \
         referee/docs/design/2026-09-28-referee-experiment-review-design.md; do
  mkdir -p "base/$(dirname $f)" && git -C <repo> show "de21013:$f" > "base/$f"   # two docs of other projects, left out on purpose
done
cp -an base/. sandbox/                            # the sandbox is base plus sandbox/analyst-iv-diagnose
(cd base && git init -q && git add -A && git commit -qm base)   # base/ is the repository at de21013 with slice 1 applied
cd sandbox/analyst-iv-diagnose
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e "../analyst-iv[llm]" -e '.[dev]'
.venv/bin/python -m pytest -q                     # 1,145 passed at the pause
```

`work/PAUSED.md` lists the steps to resume the build. `extra/claude-plans/` holds the lead session's plan files.

**Left out on purpose:** the session transcript, venvs and caches, regenerable replays (`work/partial-*`,
`work/revise-*`, `work/venvtest`, 100+ MB), the earlier-stage workspaces (`ground/`, `synth/`, `verify/`, `toy/`, ...),
`base/.git`.
