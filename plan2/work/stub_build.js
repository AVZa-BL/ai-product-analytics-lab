// usage: node stub_build.js script.js scenario [args-json]  -- run wf-build.js offline with stubbed agents
const fs = require('fs')
const src = fs.readFileSync(process.argv[2], 'utf8').replace(/^export const meta = /m, 'const meta = ')
const scenario = process.argv[3] || 'normal'
const args = process.argv[4] ? JSON.parse(process.argv[4]) : {}
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const fn = new AsyncFunction('args', 'agent', 'parallel', 'pipeline', 'log', 'phase', 'budget', 'workflow', src)

const mk = (id, title, layer, step, deps) => ({ id, title, layer, step, cut: step <= 4 ? 'before' : 'after', depends_on: deps, contract_refs: ['contract 4.3'], risk: 'low', source_files: [`analyst-iv-diagnose/src/x_${id}.py`], test_files: [`analyst-iv-diagnose/tests/test_${id}.py`], modifies_existing: [] })
let tasks = [
  mk('T00', 'Scaffold', 0, 1, []),
  mk('T01', 'Locations', 1, 1, ['T00']),
  mk('T02', 'Ledger', 1, 1, ['T00']),
  mk('T03', 'Figures', 2, 4, ['T01', 'T02']),
  mk('T04', 'Words', 2, 4, ['T01']),
  mk('T05', 'Report', 3, 5, ['T03']),
  mk('T06', 'Live run (manual)', 4, 8, ['T05']),
]
if (scenario === 'nomanual') tasks = tasks.filter(t => t.id !== 'T06')
if (scenario === 'dependonmanual') tasks[5] = Object.assign({}, tasks[5], { depends_on: ['T03', 'T06'] })
if (scenario === 'cycle') tasks[1] = Object.assign({}, tasks[1], { depends_on: ['T00', 'T04'] })
const digest = (ts) => { const text = ts.map(t => `${t.id}:${t.layer}:${t.step}:${t.depends_on.join(',')}`).join('|'); let h = 0; for (const ch of text) h = (h * 31 + ch.codePointAt(0)) % 2147483647; return h }

const labels = []
const prompts = {}
const calls = {}
const agent = async (prompt, opts) => {
  const label = (opts && opts.label) || '?'
  labels.push(label)
  prompts[label] = prompt
  calls[label] = (calls[label] || 0) + 1
  if (label === 'load-final') {
    if (scenario === 'loadfail') return { task_count: -1, layers: [], overview: [], done_ids: [], check: 0, error: "KeyError('step')" }
    let overview = tasks.map(t => Object.assign({}, t))
    if (scenario === 'badcheck') overview[3].layer = 3 // copy error: the checksum below is of the file
    const done = scenario === 'resume' ? ['T00', 'T01', 'T02'] : []
    return { task_count: tasks.length, layers: Array.from(new Set(tasks.map(t => t.layer))), overview, done_ids: done, check: digest(tasks), error: '' }
  }
  if (label.startsWith('build:')) {
    const m = /^build:(T\d\d)(:retry)?$/.exec(label)
    const id = m[1], retry = !!m[2]
    if (scenario === 'failonce' && id === 'T03' && !retry) return null
    if (scenario === 'failtwice' && id === 'T03') return null
    if (scenario === 'notgreen' && id === 'T04') return Object.assign(ok(id), { green: false })
    if (scenario === 'ruffred' && id === 'T04' && !retry) return Object.assign(ok(id), { ruff_clean: false })
    return ok(id)
  }
  if (label === 'integrate') return { suite_green: true, tests_passed: 123, ruff_clean: true, suite_seconds: '1 min', independence_test_files: ['analyst-iv-diagnose/tests/test_independence.py'], quote_check: 'ok', independence_check: 'ok', examples: '165', end_to_end: 'ok', fixes: [], unresolved: [], totals: 't' }
  throw new Error('unknown label ' + label)
}
function ok(id) {
  return { id, title: 't', section_file: `/s/${id}.md`, source_files: [], test_files: [], collected_tests: 3, examples_passing: 0, red_confirmed: id !== 'T00', green: true, ruff_clean: true, quote_check_clean: true, mutations: [{ change: 'c', caught_by: 't', caught: true }], cuts: [], contract_changes: [], deviations_from_task: [], notes_for_later_tasks: [], unverified: [] }
}
const active = { n: 0, max: 0 }
const parallel = async (thunks) => Promise.all(thunks.map(t => t().catch(e => { console.log('thunk threw', e.message); return null })))
const pipeline = async () => { throw new Error('pipeline not stubbed') }
const log = (m) => console.log('LOG', m)
const phase = (t) => console.log('PHASE', t)
fn(args, agent, parallel, pipeline, log, phase, { total: null, spent: () => 0, remaining: () => Infinity }, async () => null)
  .then(r => {
    console.log('LABELS', labels.join(' '))
    const t00 = prompts['build:T00'], t06 = prompts['build:T06'], t01 = prompts['build:T01']
    console.log('PROMPT CHECKS', JSON.stringify({
      scaffold_in_T00: !!t00 && /You are the scaffold task/.test(t00), scaffold_in_T01: !!t01 && /You are the scaffold task/.test(t01),
      manual_in_T06: !!t06 && /You are the MANUAL task/.test(t06), manual_in_T01: !!t01 && /You are the MANUAL task/.test(t01),
      retry_note_in_T03_retry: !!prompts['build:T03:retry'] && /ATTEMPT 2/.test(prompts['build:T03:retry']), attempt_note_in_T03_first: !!prompts['build:T03'] && /ATTEMPT/.test(prompts['build:T03']),
      redo_in_load: /redo = set\(\[\"T02\"\]\)/.test(prompts['load-final'] || ''),
    }))
    console.log('RETURN', JSON.stringify(Object.assign({}, r, { integrated: r.integrated ? 'present' : undefined })))
  })
  .catch(e => { console.log('THROWN:', e.message); process.exit(1) })
