import sys
from pathlib import Path

P2 = Path(sys.argv[1])
p = P2 / "wf-fix.js"
t = p.read_text(encoding="utf-8")

def sub(old, new, count=1):
    global t
    assert t.count(old) == count, (t.count(old), old[:80])
    t = t.replace(old, new)

# 1. tag attackers' results with the strategy by position, not by the name the agent chose
sub("""  const found = (await parallel(STRATEGIES.map(st => () => agent(`${COMMON}""",
    """  const attacked = (await parallel(STRATEGIES.map(st => () => agent(`${COMMON}""")
sub("""    { label: `attack:r${roundNo}:${st.key}`, phase: 'Reattack', schema: ATTACK })))).filter(Boolean)
  const fresh = found.flatMap(f => f.new_findings.map(x => Object.assign({ attacker: f.attacker }, x)))""",
    """    { label: `attack:r${roundNo}:${st.key}`, phase: 'Reattack', schema: ATTACK }))))
  attacked.forEach((r, i) => { if (!r) log(`attacker ${STRATEGIES[i].key} failed in round ${roundNo}`) })
  const found = attacked.map((r, i) => (r ? Object.assign({}, r, { strategy: STRATEGIES[i].key }) : null)).filter(Boolean)
  const fresh = found.flatMap(f => f.new_findings.map(x => Object.assign({ attacker: f.attacker, strategy: f.strategy }, x)))""")
sub("""    const mine = fresh.filter(x => x.attacker === `${st.key}` || (x.attacker || '').includes(st.key))""",
    """    const mine = fresh.filter(x => x.strategy === st.key)""")

# 2. the garbled line in the re-attack fixer prompt
sub("""exactly as the fixers of the review did:
${(fixed[0] && fixed[0].group) ? 'See the earlier fixers\\' method in your first lines of context: ' : ''}(a) failing test first;""",
    """exactly as the fixers of the review did: (a) failing test first;""")

# 3. failed fixers and unfixed attack findings are counted, not forgotten
sub("""  if (!r) { log(`FIXER FAILED for ${g.group}`); continue }
  fixed.push(r)""",
    """  if (!r) { log(`FIXER FAILED for ${g.group}`); failedGroups.push(g); continue }
  fixed.push(r)""")
sub("""const fixed = []
for (const g of GROUPS) {""",
    """const fixed = []
const failedGroups = []               // groups whose fixer returned nothing: their findings are not fixed
for (const g of GROUPS) {""")
sub("""    if (r) { fixed.push(r); reattackFixed.push(r) }""",
    """    if (r) { fixed.push(r); reattackFixed.push(r) } else { log(`FIXER FAILED for ${g.group}`); attackUnfixed.push(...mine.map(x => ({ id: x.id, why: 'the fixer did not finish; the weakness is open (kind: ' + x.kind + ', rule ' + x.rule + ')' }))) }""")
sub("""const reattackFixed = []
while (RUN_REATTACK""", """const reattackFixed = []
const attackUnfixed = []              // attack findings that no fixer fixed: {id, why}
while (RUN_REATTACK""")

# 4. the review numbers
sub("""const notFixed = fixed.flatMap(f => f.not_fixed.filter(x => groupFindingIds.includes(x.id)))
const notFixedIds = Array.from(new Set(notFixed.map(x => x.id)))
const deferredItems = DEFERRED.map(d => ({ id: d.finding_id, why: d.why })).concat(notFixedIds.map(id => ({ id, why: notFixed.find(x => x.id === id).why })))""",
    """const notFixed = fixed.flatMap(f => f.not_fixed.filter(x => groupFindingIds.includes(x.id)))
failedGroups.forEach(g => g.finding_ids.forEach(id => notFixed.push({ id, why: 'the fixer of its group did not finish; the finding is open' })))
const notFixedIds = Array.from(new Set(notFixed.map(x => x.id)))
const deferredItems = DEFERRED.map(d => ({ id: d.finding_id, why: d.why })).concat(notFixedIds.map(id => ({ id, why: notFixed.find(x => x.id === id).why })))
const attackOpen = reattackFixed.flatMap(f => f.not_fixed).concat(attackUnfixed)
const attackOpenIds = Array.from(new Set(attackOpen.map(x => x.id)))
const attackOpenItems = attackOpenIds.map(id => ({ id, why: attackOpen.find(x => x.id === id).why }))""")
sub("""  attack_findings: attackFindings,
  attack_dry_rounds: dry,
  deferred_items: deferredItems,
}""",
    """  attack_findings: attackFindings,
  attack_fixed: attackFindings - attackOpenItems.length,
  attack_dry_rounds: dry,
  deferred_items: deferredItems,
  attack_open_items: attackOpenItems,
}""")
sub("""  return {
  fixed: fixed.map(""", """  return {
  fixed: fixed.map(""", count=0) if False else None

# 5. the mutation prompt: point at the notes that exist
sub("""read tools/mutation/README.md in ${REPO}, read only, and sections 5.1 to 5.8 of ${P2}/ground/conventions.md or the slice 1 notes if it has them: grep -n 'mutation' ${NOTES.join(' ')})""",
    """read tools/mutation/README.md in ${REPO}, read only; slice 1's notes on the tool are sections 5.1 to 5.8 of ${SC}/ground/repo-conventions.md (grep -n '^### 5' on it); grep -n -i mutation on ${NOTES.join(' ')} for what slice 2's notes say)""")

# 6. the final return carries the failed groups
sub("""  reattack: { rounds: roundNo, dry_in_a_row: dry, attempts: attackAttempts, findings: attackFindings, known },""",
    """  failed_groups: failedGroups.map(g => g.group),
  reattack: { rounds: roundNo, dry_in_a_row: dry, attempts: attackAttempts, findings: attackFindings, open: attackOpenItems, known },""")

p.write_text(t, encoding="utf-8")
print("wf-fix.js patched")
