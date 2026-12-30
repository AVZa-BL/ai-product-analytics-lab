from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
p = ROOT / "assembly" / "parts_close.py"
t = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global t
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)


# 1. CIT-03: the parameters family
sub('''        ("The `parameters` family", [quote("contract", "every parameter of section 5 and the registered lists of 7.4")],
         "The contract does not say which rows of section 5 become entries, in which order, or how many. The family holds the single-value rows of "
         "the table of section 5 in the order of that table and then the registered lists of 7.4 in their order. `retention.lag_days` and "
         "`retention.ages` are read by the header and the interval levels are printed by the retention entries, so none of the three is a "
         "`parameters` entry.",
         [mod("parameters.py")], None),''',
'''        ("The `parameters` family",
         [quote("contract", "every parameter of section 5 and the registered lists of 7.4"),
          quote("contract", "Every parameter is printed in the `parameters` entries")],
         f"The plan prints {_parameter_entries(ctx)} entries: the single-value rows of the table of section 5 in the order of that table, then the "
         "registered lists of 7.4 in their order. Three names of that table, `retention.lag_days`, `retention.ages` and the interval levels, are "
         "read by the header or printed by the retention entries, so they are not `parameters` entries. The contract does not say in which order "
         "the entries stand.",
         [mod("parameters.py")], None),''')

# 2. CIT-03: Amendment 20 (the T34 amendment), a pointer
sub('''"count as declared, so a header that declares none needs a file that holds all of them.", ["T34"], ["ages"]),''',
    '''"count as declared, so a header that declares none needs a file that holds all of them. `retention.ages` is read by the header and is not a "
            "`parameters` entry (see the refinement *The `parameters` family*).", ["T34"], ["ages"]),''')

# 3. CIT-11: Amendment 2
sub('''    "modules": ("{modules} modules are slice 2's own, derived from slice 1's plan tree and quoted whole with an origin header.",''',
    '''    "modules": ("{modules} modules are slice 2's own (design 3); {derived} of them are derived from slice 1's plan tree and quoted whole with an "
                "origin header, and {new_module} is new.",''')
sub('''    values_plain = {"imported_names": _imported_names(ctx), "modules": N(ctx, "owned_modules", len(module_files), "modules listed by amendment of part 72")}''',
    '''    new_modules = [f for f in module_files if not _has_origin(f)]
    if len(new_modules) != 1:
        raise ValueError(f"amendment 'modules' says one module has no origin header; the built tree has {new_modules}")
    values_plain = {"imported_names": _imported_names(ctx), "modules": N(ctx, "owned_modules", len(module_files), "modules listed by amendment of part 72"),
                    "derived": N(ctx, "owned_derived", len(module_files) - len(new_modules), "of those modules, the ones whose built file starts with an origin header"),
                    "new_module": f"`{new_modules[0]}`"}''')
sub('''def _seg_cap(c: common.Ctx) -> common.Num:''',
    '''def _has_origin(rel: str) -> bool:
    """Whether the built file `rel` (under src/analyst_iv_diagnose) starts with an origin header."""
    return (_SRC / rel).read_text(encoding="utf-8").startswith("# Origin:")


def _parameter_entries(c: common.Ctx) -> common.Num:
    """The rows of PARAMETERS in the built parameters.py (ast, no import)."""
    tree = ast.parse((_SRC / "parameters.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "PARAMETERS" and isinstance(node.value, ast.Tuple):
            return N(c, "parameter_entries", len(node.value.elts), "rows of PARAMETERS in the built parameters.py, counted with ast")
    raise ValueError("parameters.py: no module-level tuple PARAMETERS")


def _seg_cap(c: common.Ctx) -> common.Num:''')

# 4. NEWC1-09 (T07): the clearing inputs of the blockers
sub('''        ("The printed texts of blockers and the layout of the two files",
         [quote("contract", "Not model sentences; each is written from the entries and the `Gates` object.")],
         "The contract fixes the codes and the clearing inputs of the blockers and not their printed text, and it fixes neither the layout of "
         "`diagnosis.md` nor that of `diagnosis.json`. The texts sit in one table in `gates.py` and the layouts in `tables.py` and `report.py`, as "''',
    '''        ("The printed texts of blockers and the layout of the two files",
         [quote("contract", "Not model sentences; each is written from the entries and the `Gates` object."),
          quote("contract", "none: relations, the gate and product actions need an additive headline on 7-day windows (4.3, 4.9)")],
         "The contract fixes the codes and the clearing inputs of the blockers and not their printed text, and it fixes neither the layout of "
         "`diagnosis.md` nor that of `diagnosis.json`. The clearing inputs are the contract's but for the section references that its table of 9.5 "
         "adds to the input of `relations_not_computed` (`(4.3, 4.9)`): the printed input leaves them out, since a section number means nothing in "
         "a report. The texts sit in one table in `gates.py` and the layouts in `tables.py` and `report.py`, as "''')

# 5. NEWC1-09 (T12, T11, T11, T14): four entries after the blockers entry
sub('''         [mod("gates.py"), mod("tables.py"), mod("report.py")], None),
        ("Where the two schemas are checked",''',
    '''         [mod("gates.py"), mod("tables.py"), mod("report.py")], None),
        ("The `cuts` of a ratio dimension and the reversal of the crossed cells",
         [quote("contract", "per dimension (`seg` `all`): `residual` (val; with a `(total)` row), `cuts` (cnt), `shares_withheld` (words)"),
          quote("contract", "the overall rate moves against every segment's rate (per dimension)")],
         "The contract lists `cuts` among the statistics of an additive dimension and not of a ratio one. The plan writes `cuts`, the number of "
         "values beyond the top, for the whole of a ratio dimension too, because the blocker `segments_outside_top` of 9.5 reads it; the crossed "
         "cells of a ratio write the effects and no segment row, so they have no cut and no `cuts`. The contract lists the flag `reversal` for the "
         "crossed cells and words the blocker `reversal` for a dimension; the plan raises the blocker for the crossed cells as it does for a "
         f"dimension. {q('ratio_rest')} records the owner's answer that the defaults of the ratio split stand.",
         ["T12"], None),
        ("What `rows_complete` finds in a ratio or funnel table besides the contract's list",
         [quote("contract", "no missing period between the first and the last, no duplicate row, every cell present in every period (history included), funnel steps nested")],
         "The plan adds two things to what the contract lists: a row that has a numerator and no denominator, which has no rate, and a step that "
         "the header names and no period holds (a cell that every period lacks). The count of problems of the check includes both, so a table with "
         "either one fails it.",
         ["T11"], None),
        ("The reversal of a ratio split",
         [quote("contract", "Reversal: `yes` when `R` moves against the rate of every segment with a non-zero base denominator.")],
         "The plan reads the rule as `yes` when at least two segments have a denominator in both windows and the overall rate moves against the "
         "rate of every one of them (a rate that does not move is not against). Read to the letter, the contract's wording would include a segment "
         "that leaves, whose rate change is 0 by the entry and exit rule of the same section, and so would never find a reversal beside one; the plan "
         "does not compare the segments of one window only, and one compared segment is not a reversal. This reading is the plan's own and has not "
         "been confirmed with the owner.",
         ["T11"], None),
        ("A day with no denominator in a rate series",
         [quote("contract", "ratio, the sum of the numerators over the sum of the denominators")],
         "A day whose denominator is 0 has no rate. Read literally, the sums of 4.1 keep such a day in its window. The plan withholds the range "
         "instead, so that no figure rests on a day that has no rate: a window that holds such a day is not whole, a pair of windows with one has "
         "no range, and the history of the series stops at the first window that has one. No blocker of 9.5 names this case.",
         ["T14"], None),
        ("Where the two schemas are checked",''')

p.write_text(t, encoding="utf-8")
print("parts_close.py patched")
