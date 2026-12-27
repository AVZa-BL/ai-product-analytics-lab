"""Harden wf-build.js: checksum + structure checks on the loaded overview, redo that really starts over,
dependency skipping, one automatic retry, non-green results are not 'done'."""
import sys

P = sys.argv[1]
s = open(P, encoding="utf-8").read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)


# 1. schema: checksum and error text
sub("""    done_ids: { type: 'array', items: { type: 'string' }, description: 'the id of every task whose result file in the status folder says it is finished (copied from the script output)' },
  },
  required: ['task_count', 'layers', 'overview', 'done_ids'],
}""", """    done_ids: { type: 'array', items: { type: 'string' }, description: 'the id of every task whose result file in the status folder says it is finished (copied from the script output)' },
    check: { type: 'integer', description: 'the number the script printed under "check", copied, not computed by you' },
    error: { type: 'string', description: 'the error text the script printed, or an empty string' },
  },
  required: ['task_count', 'layers', 'overview', 'done_ids', 'check', 'error'],
}""")

# 2. the Load block, from phase('Load') up to the overview line
i = s.index("phase('Load')\n")
j = s.index("const overview = JSON.stringify(")
new_load = r"""const isManual = (t) => /^live run/i.test(t.title)
// the same arithmetic as the Python snippet below: a checksum of the part of the overview that decides the order of work
const digest = (ts) => {
  const text = ts.map(t => `${t.id}:${t.layer}:${t.step}:${t.depends_on.join(',')}`).join('|')
  let h = 0
  for (const ch of text) h = (h * 31 + ch.codePointAt(0)) % 2147483647
  return h
}

phase('Load')
const loaded = await agent(`Run this Python snippet and return what it prints, as the structured result (copy its printed JSON; do not retype, reorder or shorten anything).

python3 - <<'PY'
import json, glob, os

def digest(tasks):
    text = "|".join(f"{t['id']}:{t['layer']}:{t['step']}:{','.join(t['depends_on'])}" for t in tasks)
    h = 0
    for ch in text:
        h = (h * 31 + ord(ch)) % 2147483647
    return h

try:
    d = json.load(open("${FINAL_PATH}"))
    keys = ["id", "title", "layer", "step", "cut", "depends_on", "contract_refs", "risk", "source_files", "test_files", "modifies_existing"]
    redo = set(${JSON.stringify(REDO)})
    done = []
    for p in sorted(glob.glob("${STATUS}/*.result.json")):
        r = json.load(open(p))
        if r.get("id") in redo:
            os.replace(p, p + ".old")
            journal = p[: -len(".result.json")] + ".log"
            if os.path.exists(journal):
                os.replace(journal, journal + ".old")
            continue
        if r.get("green") and r.get("ruff_clean") and os.path.exists(r.get("section_file", "")):
            done.append(r["id"])
    out = {
        "task_count": len(d["tasks"]),
        "layers": sorted({t["layer"] for t in d["tasks"]}),
        "overview": [{k: t[k] for k in keys} for t in d["tasks"]],
        "done_ids": done,
        "check": digest(d["tasks"]),
        "error": "",
    }
except Exception as e:
    out = {"task_count": -1, "layers": [], "overview": [], "done_ids": [], "check": 0, "error": repr(e)}
print(json.dumps(out))
PY

If the snippet itself cannot run, return task_count = -1, layers = [], overview = [], done_ids = [], check = 0 and the error text.`,
  { label: 'load-final', phase: 'Load', schema: LOADED })
if (!loaded || loaded.task_count < 1) throw new Error(`final.json did not load${loaded && loaded.error ? ': ' + loaded.error : ''}`)
if (loaded.overview.length !== loaded.task_count) throw new Error(`overview has ${loaded.overview.length} entries, file has ${loaded.task_count} tasks`)
const tasks = loaded.overview
if (digest(tasks) !== loaded.check) throw new Error('the overview the loader returned does not match final.json (checksum differs): run the workflow again')
const layerNumbers = Array.from(new Set(tasks.map(t => t.layer))).sort((a, b) => a - b)
if (layerNumbers.join(',') !== loaded.layers.slice().sort((a, b) => a - b).join(',')) throw new Error('layer list does not match the overview')
const byId = new Map(tasks.map(t => [t.id, t]))
if (byId.size !== tasks.length) throw new Error('duplicate task ids in final.json')
for (const t of tasks) {
  for (const d of t.depends_on) {
    const u = byId.get(d)
    if (!u) throw new Error(`${t.id} depends on unknown task ${d}`)
    if (u.layer >= t.layer) throw new Error(`${t.id} (layer ${t.layer}) depends on ${d} (layer ${u.layer}): a dependency must be in a lower layer`)
  }
}
const manualTasks = tasks.filter(isManual)
if (manualTasks.length !== 1) throw new Error(`the plan needs exactly one task whose title begins with "Live run", found ${manualTasks.length}`)
if (tasks.some(t => t.depends_on.includes(manualTasks[0].id))) throw new Error(`a task depends on the manual task ${manualTasks[0].id}`)
const doneIds = new Set(loaded.done_ids)
log(`${tasks.length} tasks in layers ${layerNumbers.join(', ')}; manual task ${manualTasks[0].id}; already built: ${Array.from(doneIds).join(', ') || 'none'}`)

"""
s = s[:i] + new_load + s[j:]

# 3. the manual predicate is defined once, above
sub("const isManual = (t) => /^live run/i.test(t.title)\n\nconst writerPrompt", "const writerPrompt")

# 4. writer prompt takes the attempt number
sub("const writerPrompt = (t) => `You are the section writer", "const writerPrompt = (t, attempt = 1) => `You are the section writer")
sub("\n## Context\n- Binding decisions:", "\n${attempt > 1 ? `ATTEMPT ${attempt}: an earlier attempt of this task ended without a green result (it was cut off, or it reported a failure). The journal and the files show where it stopped: check them and continue; start a file over only when it is unusable.\n` : ''}\n## Context\n- Binding decisions:")

# 5. runLayer: skip tasks whose dependencies have no section, retry once, count only green results
i = s.index("const sections = [] //")
j = s.index("phase('Scaffold')")
new_run = r"""const sections = [] // results of the writers that ran in this run; earlier results are in the status folder
const skipped = [] // tasks not started because a dependency has no section
const retried = [] // tasks that needed a second attempt

const runLayer = async (layer, label) => {
  const open = tasks.filter(t => t.layer === layer && !doneIds.has(t.id))
  const blocked = open.filter(t => t.depends_on.some(d => !doneIds.has(d)))
  blocked.forEach(t => {
    log(`SKIPPED ${t.id}: it depends on ${t.depends_on.filter(d => !doneIds.has(d)).join(', ')}, which has no section`)
    skipped.push(t.id)
  })
  let group = open.filter(t => !blocked.includes(t))
  if (!group.length) { log(`layer ${layer}: nothing to build`); return }
  for (let attempt = 1; attempt <= 2 && group.length; attempt++) {
    log(`layer ${layer}, attempt ${attempt}: ${group.map(t => t.id).join(', ')}`)
    const results = await parallel(group.map(t => () => agent(writerPrompt(t, attempt), { label: attempt === 1 ? `build:${t.id}` : `build:${t.id}:retry`, phase: label, schema: SECTION })))
    const again = []
    results.forEach((r, i) => {
      const t = group[i]
      if (!r) { log(`WRITER FAILED (attempt ${attempt}): ${t.id} returned nothing`); again.push(t); return }
      if (r.id !== t.id) log(`NOTE: the writer of ${t.id} returned the id ${r.id}`)
      if (!r.green || !r.ruff_clean) { log(`WRITER NOT GREEN (attempt ${attempt}): ${t.id}: green ${r.green}, ruff_clean ${r.ruff_clean}`); again.push(t); return }
      if (!r.quote_check_clean) log(`NOTE: ${t.id} reports quote-check problems; the integrator checks every section again`)
      if (attempt > 1) retried.push(t.id)
      sections.push(r)
      doneIds.add(t.id)
    })
    group = again
  }
}

"""
s = s[:i] + new_run + s[j:]

# 6. returns carry the new lists
sub("return { stopped_before_integration: true, only_layers: ONLY_LAYERS, failedIds, done_before_this_run: loaded.done_ids,",
    "return { stopped_before_integration: true, only_layers: ONLY_LAYERS, failedIds, skipped, retried, done_before_this_run: loaded.done_ids,")
sub("failedIds, integrated }", "failedIds, skipped, retried, integrated }")

open(P, "w", encoding="utf-8").write(s)
print("patched", P)
