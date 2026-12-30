import ast, sys
def names(path):
    tree = ast.parse(open(path).read())
    out = []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.append(n.name)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name): out.append(t.id)
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            out.append(n.target.id)
    return out
base = "base/analyst-iv/src/analyst_iv/report.py"
here = "sandbox2/analyst-iv-diagnose/src/analyst_iv_diagnose/"
o = names(base)
print("origin defs", len(o), len(set(o)))
r = set(names(here + "report.py")); t = set(names(here + "tables.py"))
tables_origin = {"_INVISIBLE","_LEAD","_escape","escape_prose","_protect","_MARKS","_controls","_withheld","_code","_not_supported"}
kept = {"Status","_section","ENTRY_TEXT_CHARS"}
adapted = {"REPORT_VERSION","OUTPUT_NAMES","render_markdown","_headline","_inputs","_mapping","_questions","_entry","_sentence","_sentences","_attempt_line","_provenance","_attempts_json","_dropped_json","_gates_json","render_json","missing_blockers","write_outputs","_CUT"}
oset = set(o)
print("kept+adapted in origin:", len((kept|adapted)&oset), "of", len(kept|adapted))
print("tables origin names in origin:", len(tables_origin & oset))
print("kept&adapted in report.py here:", len((kept|adapted)&r))
left_report = oset - kept - adapted
print("left out of report.py:", len(left_report))
left_tables = oset - tables_origin
print("left out of tables.py:", len(left_tables))
print("left out of report.py and not in tables:", len(left_report - tables_origin))
print(sorted(left_report - tables_origin))
