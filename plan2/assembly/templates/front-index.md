## Index of the tasks

*Step* is the design's build step (design 12). *Layer*: a task depends only on tasks of lower layers, so the tasks of one layer do not depend on each other. *Depends on* lists what the task needs from earlier tasks. *Part* is the side of the cut line ({{cut_task}}): the first part is complete without the second. Files are relative to `analyst-iv-diagnose/`; `..` is the repository root. *Creates* lists the files a task writes whole, *changes* the files that already exist when it runs. *Tests* is the number of cases that the task's own test files collected when it was built (a parametrized row counts one); together they are {{tests_index_sum}}, and the finished tree collects {{tests_collected}}, because {{tests_changed_tasks}} tasks change files under `tests/` that earlier tasks wrote and add cases to them. *Risk* is the planning judgement of how costly a mistake in the task would be.

{{index_table}}
