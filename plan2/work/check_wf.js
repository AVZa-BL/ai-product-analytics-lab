// usage: node check_wf.js script.js  -- syntax-check a workflow script by compiling it as the body of an async function
const fs = require('fs')
const src = fs.readFileSync(process.argv[2], 'utf8').replace(/^export const meta = /m, 'const meta = ')
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
try {
  new AsyncFunction('args', 'agent', 'parallel', 'pipeline', 'log', 'phase', 'budget', 'workflow', src)
  console.log('syntax ok:', process.argv[2])
} catch (e) {
  console.error('SYNTAX ERROR:', e.message)
  process.exit(1)
}
