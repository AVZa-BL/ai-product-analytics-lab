// usage: node stub_critique.js script.js scenario  -- run wf-critique.js offline with stubbed agents
const fs = require('fs')
const src = fs.readFileSync(process.argv[2], 'utf8').replace(/^export const meta = /m, 'const meta = ')
const scenario = process.argv[3] || 'normal'
const args = { taskRanges: [['the task sections of T00 to T09'], ['T10 to T19'], ['T20 to T30']], ownerDecisions: 'Q1: assumed A' }
if (process.env.KNOWN) args.knownFindings = JSON.parse(fs.readFileSync(process.env.KNOWN, 'utf8')).knownFindings
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const fn = new AsyncFunction('args', 'agent', 'parallel', 'pipeline', 'log', 'phase', 'budget', 'workflow', src)
const labels = []
const mkf = (id, sev, conf) => ({ id, severity: sev, area: 'T01', claim: 'c', evidence: 'e', reproducer: '', proposed_fix: 'p', needs_owner: false, confidence: conf })
const agent = async (prompt, opts) => {
  const label = opts.label
  labels.push(label)
  if (label.startsWith('review:')) {
    const key = label.slice(7)
    if (scenario === 'lensmissing' && key === 'safety') return null
    const findings = scenario === 'none' ? [] : [mkf('X-01', 'major', 'read only'), mkf('X-02', 'minor', 'verified by running'), mkf(`${key.slice(0, 3).toUpperCase()}-09`, 'blocker', 'inferred')]
    return { lens: key, findings, checked: ['a'], not_checked: [], table: '|t|' }
  }
  if (label.startsWith('refute:')) {
    const id = label.slice(7)
    return { id, reproduced: !id.endsWith('-09'), refuted: id.endsWith('-09'), severity_after: 'major', why: 'w', evidence: 'ev' }
  }
  if (label.startsWith('triage')) {
    const standing = JSON.parse(/Findings that stand \(with the lens that raised them\): (\[.*\])\n/.exec(prompt)[1])
    const ids = standing.map(f => f.id)
    const again = label !== 'triage'
    let groupIds = ids.slice(), deferred = [], rejected = [], questions = []
    if (scenario === 'split') { groupIds = ids.slice(0, ids.length - 6); deferred = [{ finding_id: ids[ids.length - 6], why: 'w', record_as: 'limits' }, { finding_id: ids[ids.length - 5], why: 'w', record_as: 'limits' }]; rejected = [{ finding_id: ids[ids.length - 4], why: 'w' }, { finding_id: ids[ids.length - 3], why: 'w' }]; questions = [{ id: 'Q1', question: 'q?', why_it_matters: 'y', options: [{ label: 'a', consequence: 'c' }, { label: 'b', consequence: 'c' }], recommended: 'a', reason: 'r', finding_ids: ids.slice(-2) }] }
    if (scenario === 'triageleft' && !again) groupIds = ids.slice(0, -1)
    if (scenario === 'triagebad') { groupIds = ids.slice(0, -1).concat([ids[0], 'NOPE-01']) }
    return { fix_groups: [{ group: 'F1', title: 't', finding_ids: groupIds, tasks: ['T01'], instructions: 'i', severity: 'major' }], deferred, rejected, owner_questions: questions, summary: `standing ${ids.length}` + (again ? ' (again)' : '') }
  }
  throw new Error('unknown label ' + label)
}
const parallel = async (thunks) => Promise.all(thunks.map(t => t().catch(e => { console.log('thunk threw', e.message); return null })))
const pipeline = async (items, ...stages) => Promise.all(items.map(async (item, i) => { try { let prev = item; for (const st of stages) prev = await st(prev, item, i); return prev } catch (e) { console.log('pipeline item threw', e.message); return null } }))
const log = (m) => console.log('LOG', m)
const phase = (t) => console.log('PHASE', t)
fn(args, agent, parallel, pipeline, log, phase, { total: null, spent: () => 0, remaining: () => Infinity }, async () => null)
  .then(r => { if (process.env.DUMP) fs.writeFileSync(process.env.DUMP, JSON.stringify(r)); console.log('RETURN', JSON.stringify({ lenses: r.lenses.map(l => l.key).join(','), counts: r.counts, missing: r.missing_lenses, summary: r.triage.summary, standing_ids_unique: new Set(r.standing.map(f => f.id)).size === r.standing.length, accounting: r.accounting, sample: r.standing.slice(0, 3).map(f => f.id + '@' + f.lens) })); console.log('LABEL COUNT', labels.length, 'refutes', labels.filter(l => l.startsWith('refute:')).length) })
  .catch(e => { console.log('THROWN:', e.message); process.exit(1) })
