const FIXED = {
  type: 'object',
  properties: {
    group: { type: 'string' },
    findings: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, outcome: { type: 'string', enum: ['fixed', 'not reproduced', 'not fixed on purpose', 'cut'] }, note: { type: 'string' } }, required: ['id', 'outcome', 'note'] } },
    tests_added_or_changed: { type: 'array', items: { type: 'string' }, description: 'test ids, and what each guards' },
    red_confirmed: { type: 'boolean', description: 'each new or changed test failed before the fix, for the right reason' },
    green: { type: 'boolean', description: 'the whole suite passed after the fix' },
    suite_summary: { type: 'string', description: 'the pytest summary line of the whole-suite run' },
    ruff_clean: { type: 'boolean' },
    mutations: { type: 'array', items: { type: 'object', properties: { task: { type: 'string' }, change: { type: 'string' }, caught_by: { type: 'string' }, caught: { type: 'boolean' } }, required: ['task', 'change', 'caught_by', 'caught'] } },
    files_changed: { type: 'array', items: { type: 'string' } },
    tasks_touched: { type: 'array', items: { type: 'string' } },
    sections_regenerated: { type: 'array', items: { type: 'string' } },
    contract_changes: { type: 'array', items: { type: 'string' } },
    cuts: { type: 'array', items: { type: 'string' } },
    unverified: { type: 'array', items: { type: 'string' } },
    final_json_notes: { type: 'array', items: { type: 'string' }, description: 'for the lead: tasks whose modifies_existing or depends_on in final.json must change, and why' },
    notes_for_later_tasks: { type: 'array', items: { type: 'string' } },
  },
  required: ['group', 'findings', 'tests_added_or_changed', 'red_confirmed', 'green', 'suite_summary', 'ruff_clean', 'mutations', 'files_changed', 'tasks_touched', 'sections_regenerated', 'contract_changes', 'cuts', 'unverified', 'final_json_notes', 'notes_for_later_tasks'],
}

