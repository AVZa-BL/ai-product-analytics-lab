// usage: node stub_wf.js script.js args.json [scenario]  -- run a workflow script offline with stubbed agents
const fs = require('fs')
const src = fs.readFileSync(process.argv[2], 'utf8').replace(/^export const meta = /m, 'const meta = ')
const args = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'))
const scenario = process.argv[4] || 'normal'
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const fn = new AsyncFunction('args', 'agent', 'parallel', 'pipeline', 'log', 'phase', 'budget', 'workflow', src)
const labels = []
let attackRound = {}
const counts = { mutants: 100, killed: 90, survived: 10, uncovered: 0, timeouts: 0 }
const agent = async (prompt, opts) => {
  const label = (opts && opts.label) || '?'
  labels.push(label)
  if (label.startsWith('fix:')) {
    const grp = label.slice(4)
    if (scenario === 'failedfix' && grp === 'F2') return null
    const notFixed = []
    if (grp === 'F1') notFixed.push({ id: 'A-2', why: 'could not reproduce' })
    if (grp.startsWith('R1-')) notFixed.push({ id: 'ATT-1', why: 'needs a contract change' })
    return { group: grp, tests_added_or_changed: ['t1'], red_confirmed: true, green: true, suite_summary: '10 passed', ruff_clean: true,
      mutations: [{ task: 'T01', change: 'c', caught_by: 't1', caught: true }], files_changed: ['x'], tasks_touched: ['T01'], sections_regenerated: ['T01'],
      contract_changes: [], cuts: [], not_fixed: notFixed, unverified: [] }
  }
  if (label.startsWith('attack:')) {
    const m = /attack:r(\d+):(\w+)/.exec(label)
    const round = +m[1], key = m[2]
    const finds = (round === 1 && (key === 'figures' || key === 'words')) || (round === 2 && key === 'gates')
    return { round, attacker: 'agent-chosen name ' + key, attempts: 100, classes_tried: ['c'], notes: '',
      new_findings: finds ? [{ id: `ATT-${round}-${key}`, severity: 'major', kind: 'false accept', rule: 'D2', klass: 'k', input: 'i', outcome: 'o', why_wrong: 'w', reproducer: '/x' }] : [] }
  }
  if (label === 'mutation') return { ran: true, commands: ['run', 'analyze'], target: 't', first: counts, final: counts, hold_first: counts, hold_final: counts, survivors: [], tests_added: [], tasks_touched: [], summary: 'S.', paragraph: 'P.', not_covered: [], sections_regenerated: [] }
  if (label === 'refresh') {
    console.log('--- refresh prompt mentions review.json:', /review\.json = \{/.test(prompt), 'mutation.json:', /mutation\.json = \{/.test(prompt))
    const r = /review\.json = (\{.*\})\n/.exec(prompt)
    console.log('--- review json:', r ? r[1] : 'NOT FOUND')
    return { suite_green: true, tests_passed: 1, suite_summary: '', ruff_clean: true, quote_check: '', independence_check: '', examples: '', end_to_end: '', totals: '', records_rewritten: [], assemble_summary: '', document_lines: 1, scratch_paths_left: 0, unresolved: [] }
  }
  if (label.startsWith('replay:')) return { round: +label.slice(7), clean: scenario !== 'dirty', command: 'c', report: '/r', summary_line: '', first_run_fatal: [], soft_differences: [], fixes: [], unresolved: scenario === 'dirty' ? ['x'] : [] }
  throw new Error('unknown label ' + label)
}
const parallel = async (thunks) => Promise.all(thunks.map(t => t().catch(e => { console.log('thunk threw', e.message); return null })))
const pipeline = async () => { throw new Error('pipeline not stubbed') }
const log = (m) => console.log('LOG', m)
const phase = (t) => console.log('PHASE', t)
fn(args, agent, parallel, pipeline, log, phase, { total: null, spent: () => 0, remaining: () => Infinity }, async () => null)
  .then(r => { console.log('LABELS', labels.join(' ')); console.log('RETURN', JSON.stringify({ failed_groups: r.failed_groups, reattack: { rounds: r.reattack.rounds, dry: r.reattack.dry_in_a_row, attempts: r.reattack.attempts, findings: r.reattack.findings, open: r.reattack.open }, review: r.review, replayed_clean: r.replayed && r.replayed.clean })) })
  .catch(e => { console.log('THROWN:', e.message); process.exit(1) })
