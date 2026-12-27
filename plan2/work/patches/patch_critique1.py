"""wf-critique.js: every standing finding must land in exactly one place after triage (fix group, deferred, rejected, owner question)."""
import sys

P = sys.argv[1]
s = open(P, encoding="utf-8").read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)


# 1. owner questions name the findings that raised them
sub("""          recommended: { type: 'string' },
          reason: { type: 'string' },
        },
        required: ['id', 'question', 'why_it_matters', 'options', 'recommended', 'reason'],""",
    """          recommended: { type: 'string' },
          reason: { type: 'string' },
          finding_ids: { type: 'array', items: { type: 'string' }, description: 'the standing findings that this question settles (each finding is settled by exactly one place: a fix group, deferred, rejected or an owner question)' },
        },
        required: ['id', 'question', 'why_it_matters', 'options', 'recommended', 'reason', 'finding_ids'],""")

# 2. the prompt says it
sub("Owner's answers so far: ${OWNER}.\n\nFindings that stand",
    "Owner's answers so far: ${OWNER}. (8) Every finding that stands is settled in exactly one place: the finding_ids of one fix group, or deferred, or rejected, or the finding_ids of one owner question; none is left out and none is named twice. A finding that is partly a fix and partly a limit is split by you: put it in the fix group and record the accepted remainder in that group's instructions.\n\nFindings that stand")

# 3. the triage call becomes a checked loop
i = s.index("const triage = await agent(`You are the triager")
j = s.index("return {\n  lenses:")
block = s[i:j]
assert block.rstrip().endswith("{ label: 'triage', phase: 'Triage', schema: TRIAGE })")
new_block = block.rstrip().replace("const triage = await agent(", "const triagePrompt = (", 1)
# turn "const triagePrompt = (`...`,\n  { label ... })" into a prompt string constant
assert new_block.endswith(",\n  { label: 'triage', phase: 'Triage', schema: TRIAGE })")
new_block = new_block[: -len(",\n  { label: 'triage', phase: 'Triage', schema: TRIAGE })")] + ")\n"
new_block = new_block.replace("const triagePrompt = (`", "const triagePrompt = `", 1)
assert new_block.rstrip().endswith("`)")
new_block = new_block.rstrip()[:-1] + "\n"  # drop the closing parenthesis

check = r"""
// Every standing finding is settled in exactly one place; the ids a triager names must be real.
const settle = (t) => {
  const ids = surviving.map(f => f.id)
  const known = new Set(allFindings.map(f => f.id))
  const where = new Map(ids.map(id => [id, []]))
  const put = (id, place) => { if (where.has(id)) where.get(id).push(place); else if (!known.has(id)) unknown.push(`${id} (${place})`) }
  const unknown = []
  t.fix_groups.forEach(g => g.finding_ids.forEach(id => put(id, `group ${g.group}`)))
  t.deferred.forEach(d => put(d.finding_id, 'deferred'))
  t.rejected.forEach(d => put(d.finding_id, 'rejected'))
  t.owner_questions.forEach(q => q.finding_ids.forEach(id => put(id, `question ${q.id}`)))
  const left_out = ids.filter(id => where.get(id).length === 0)
  const named_twice = ids.filter(id => where.get(id).length > 1).map(id => `${id}: ${where.get(id).join(' and ')}`)
  return { left_out, named_twice, unknown }
}
let triage = await agent(triagePrompt, { label: 'triage', phase: 'Triage', schema: TRIAGE })
let accounting = settle(triage)
for (let round = 1; round <= 2 && (accounting.left_out.length || accounting.named_twice.length || accounting.unknown.length); round++) {
  log(`TRIAGE round ${round}: left out ${accounting.left_out.length}, named twice ${accounting.named_twice.length}, unknown ids ${accounting.unknown.length}; asking again`)
  triage = await agent(`${triagePrompt}\n\nYour previous answer: ${JSON.stringify(triage)}\n\nIt does not settle every finding exactly once. Left out (named nowhere): ${JSON.stringify(accounting.left_out)}. Named in more than one place: ${JSON.stringify(accounting.named_twice)}. Ids that are not findings: ${JSON.stringify(accounting.unknown)}. Return the complete corrected answer: keep every decision that was right, settle the left-out findings, name each finding once, and remove the unknown ids.`,
    { label: `triage:again-${round}`, phase: 'Triage', schema: TRIAGE })
  accounting = settle(triage)
}
if (accounting.left_out.length || accounting.named_twice.length || accounting.unknown.length) log(`TRIAGE STILL INCOMPLETE: ${JSON.stringify(accounting)}`)

"""
s = s[:i] + new_block + check + s[j:]

# 4. the result carries the accounting
sub("  missing_lenses: missingLenses,\n  triage,\n  standing: surviving,\n}",
    "  missing_lenses: missingLenses,\n  triage,\n  accounting,\n  standing: surviving,\n}")

open(P, "w", encoding="utf-8").write(s)
print("patched", P)
