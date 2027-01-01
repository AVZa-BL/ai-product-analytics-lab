### Mutation evidence

While each task was built, small changes were made by hand to its finished code (a comparison flipped, a clause dropped, a constant moved), the task's tests were run against each change on a copy of the tree, and the change was undone. This is a {{gl_mutation_check}}. A change that makes a test fail is *refused* (the glossary says *caught*). A change that passes every test is *not refused*: either no input can tell it from the original (an equivalent change), or a behaviour has no test. The changes were chosen by hand for each task and are not exhaustive; the table says what was tried, not that nothing else could slip through. The counts are the ones that Step 5 of each task states, read from the same records. {{q_closing}} asks whether the per-task lists of this part are kept.

Over {{tasks_with_records}} tasks, {{mutations_total}} changes were tried: {{mutations_caught}} refused and {{mutations_not_caught}} not refused. Of the {{mutations_not_caught}}, {{mutations_equivalent}} are called equivalent by their own note; the other not-refused changes are listed below with the reason that the task's own note gives. {{tasks_not_refused}} tasks have at least one change that no test refuses.

{{mutation_table}}

The changes of {{earlier_base_first}} to {{earlier_base_last}} were tried on a larger base that the plan was first written against, before it was moved onto slice 1 as it stands on main. On the final tree only some of them were tried a second time (the tasks {{run_again}}); the counts of the others are those of the earlier base, and nothing in this document says that the same changes would be refused by the tests of the final tree. A run over the final tree, made by a tool and not by hand, is reported after these lists ({{tool_run_link}}); it does not replace these counts, since it does not make the changes that these records name.

The others, {{own_build_n}} tasks, were tried when their own task was built, on the tree as that task left it ("its own build" in the table), and later tasks changed that tree. {{requoted_n}} of them created a source file that a later task changes ({{requoted_tasks}}): for those the plan does not show that the refused changes are still refused after the later change.

#### Changes that no test refuses

Each entry is the change, then the note of the task on why no test refuses it.

{{not_refused_list}}
