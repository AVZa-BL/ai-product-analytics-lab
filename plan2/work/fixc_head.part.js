export const meta = {
  name: 'analyst-iv-diagnose-fix-c',
  description: 'Fix the confirmed findings of the review of T33 to T37, test first, one fix group after another in the shared sandbox, bringing the records and the sections of every touched task up to date',
  phases: [
    { title: 'Fix', detail: 'one fixer per group, one after another: reproduce, failing test, fix, whole suite, mutation check of the fix, records and sections written again' },
  ],
}

const SC = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad'
const P2 = `${SC}/plan2`
const REPO = '/home/user/ai-product-analytics-lab'
const BASE = `${P2}/base2`
const CONTRACT = `${BASE}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md`
const DESIGN = `${BASE}/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-design.md`
const SANDBOX = `${P2}/sandbox2`
const PROJECT = `${SANDBOX}/analyst-iv-diagnose`
const BASELINE = `${P2}/baseline3`
const TOOLS = `${P2}/tools`
const SECTIONS = `${P2}/sections`
const STATUS = `${P2}/status`
const WORK = `${P2}/work`
const REVIEW = `${WORK}/review-T37`
const REPLAYROOT = `${WORK}/partial-h/root`
const TOOLENV = `export PLAN_PROJECT=analyst-iv-diagnose PLAN_SANDBOX=${SANDBOX} PLAN_BASELINE=${BASELINE} PLAN_CONTRACT=${CONTRACT} PLAN_WORK=${WORK}`

