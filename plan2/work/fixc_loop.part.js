phase('Fix')
const fixed = []
for (const g of GROUPS) {
  log(`fix group ${g.group}: ${g.title}`)
  const r = await agent(`${COMMON}

You are the fixer for group ${g.group}: "${g.title}". The findings of the group, in full, are in ${REVIEW}/groups/${g.group}.json (read it first). The lead's brief for the group:
${g.brief}`, { label: `fix:${g.group}`, phase: 'Fix', schema: FIXED })
  if (!r) { log(`FIXER FAILED for ${g.group}`); continue }
  fixed.push(r)
  log(`group ${g.group}: green=${r.green} red_confirmed=${r.red_confirmed} suite=${r.suite_summary}`)
}

return { fixed, failed: GROUPS.filter(g => !fixed.some(f => f.group === g.group)).map(g => g.group) }
