"""Add two optional, data-driven parts to the assembly: the mutation tool bullet and 'How this plan was reviewed'.

Each replacement must match exactly once; nothing is written unless every one does.
"""
import sys
from pathlib import Path

P2 = Path(sys.argv[1])
edits = []

# ---------------------------------------------------------------- build_parts.py
bp = P2 / "assembly" / "build_parts.py"
text = bp.read_text(encoding="utf-8")

# 1. the two functions, placed before compute_facts
anchor = "def compute_facts(final: dict, results: dict[str, dict], integration: dict, owner: dict) -> dict[str, str]:\n"
new_funcs = '''def mutation_paths() -> str:
    """The source files that the repository's mutation tool is told to mutate: every module of the package that holds logic
    (not the package marker, the module entry point or the command line), as the tool's substring filter wants them."""
    root = SANDBOX / PROJECT / "src"
    files = sorted(p for p in root.rglob("*.py") if p.stem not in ("__init__", "__main__", "cli"))
    return ",".join(str(p.relative_to(root)) for p in files)


def mutation_tool_bullet() -> str:
    """The third bullet of the mutation evidence: what is recommended when the tool was not run (no data/mutation.json),
    or what the run found (the paragraph and the commands of data/mutation.json, written once from the run)."""
    path = DATA / "mutation.json"
    if path.is_file():
        run = json.loads(path.read_text(encoding="utf-8"))
        for key in ("paragraph", "commands"):
            if not run.get(key):
                die(f"{path.name} has no {key}")
        commands = "\\n".join(run["commands"])
        return f"- **The tool, run.** {run['paragraph'].strip()}\\n\\n  The commands, from the repository root:\\n\\n```bash\\n{commands}\\n```"
    return (
        "- **The tool, once.** A run of `tools/mutation` is recommended before the merge, not done, and not a condition of the merge; "
        "the person who merges runs it or decides not to, and its result goes into the merge commit's message. "
        "Run it from the repository root with a venv outside the repository (it copies the whole repository for the base and for every worker, "
        f"and its ignore list lacks `.venv`, so the project's venv of about {venv_mb()} MB would be copied each time): "
        f"`MUT_OUT=\\"$(mktemp -d)\\" \\"$VENV/bin/python\\" tools/mutation/run.py {PROJECT} --only {mutation_paths()} --no-all --workers 4`. "
        "No time is estimated: slice 1's run on a comparable set of modules is the guide."
    )


LENSES = {
    "coverage-design": "every requirement of the design traced to a task, a test and code",
    "coverage-contract": "every list, parameter, rule and example of the contract traced to code and tests",
    "minimalism-a": "the rule that nothing stays unless something breaks without it, applied to steps 1 to 4",
    "minimalism-b": "the same rule applied to steps 5 to 8",
    "loopholes-figures": "attempts to pass a false number through the figure checks",
    "loopholes-words": "attempts to pass a causal, absolute or forecast wording through the word checks",
    "loopholes-gates": "attempts to pass a sentence that binding, the gates or the product-action conditions should refuse",
    "newcomer-1": "a reader who knows nothing of the project follows the first third of the plan",
    "newcomer-2": "the same reader follows the middle third",
    "newcomer-3": "the same reader follows the last third and the closing sections",
    "safety": "network, credentials, untrusted input and what the report may claim",
    "statistics-decomposition": "the arithmetic of the splits, shares and mix and rate effects",
    "statistics-signal": "the usual range, the onset, the chance count and the retention intervals",
    "copies": "the copies of slice 1 files, the base repository and the patches",
}


def render_review(review: dict) -> str:
    """The section How this plan was reviewed, from data/review.json (written once from the critique and fix runs)."""
    need = ["critics", "findings", "refuted", "fixed", "fix_groups", "deferred", "rejected", "attack_rounds", "attack_attempts", "attack_findings", "attack_dry_rounds"]
    missing = [k for k in need if k not in review]
    if missing:
        die(f"data/review.json lacks {', '.join(missing)}")
    rows = []
    for c in review["critics"]:
        if c["lens"] not in LENSES:
            die(f"data/review.json names a critic with no description: {c['lens']!r}")
        rows.append(f"| {c['lens']} | {LENSES[c['lens']]} | {c['findings']} |")
    if sum(c["findings"] for c in review["critics"]) != review["findings"]:
        die("data/review.json: the findings of the critics do not add up to the total")
    out = [
        "## How this plan was reviewed",
        "",
        f"After it was built and replayed, the plan was read by {len(review['critics'])} independent critics, each from one angle. "
        "A skeptic then tried to refute each serious finding that no critic had shown by running something, and one triager sorted what stood into fixes, deferred items, rejected items and questions for the owner.",
        "",
        "| Critic | What it checked | Findings |",
        "| --- | --- | ---: |",
        *rows,
        "",
        f"Of the {n(review['findings'])} findings, {n(review['refuted'])} were refuted by a skeptic or rejected by the triager, "
        f"{n(review['fixed'])} were fixed in {review['fix_groups']} groups (each test first, at the source, with every section that quotes it written again and the whole plan replayed again), "
        f"and {n(review['deferred'])} were deferred and are listed below with the reason. "
        f"After the fixes, attackers tried to get a false, unsupported or unfaithful sentence past the verifier, and to get a legitimate one refused: "
        f"{review['attack_rounds']} rounds, {n(review['attack_attempts'])} attempts, {n(review['attack_findings'])} new weaknesses found and fixed; the attacks stopped when {review['attack_dry_rounds']} rounds in a row found nothing new. "
        "That says what the attackers tried, not that no weakness is left.",
    ]
    if review.get("deferred_items"):
        out += ["", "Deferred findings:", ""]
        out += [f"- **{d['id']}.** {d['why']}" for d in review["deferred_items"]]
    return "\\n".join(out)


'''
assert text.count(anchor) == 1
edits.append((anchor, new_funcs + anchor))

# 2. the fact
fact_old = '        "venv_mb": venv_mb(),\n'
fact_new = '        "venv_mb": venv_mb(),\n        "mutation_tool_bullet": mutation_tool_bullet(),\n'
assert text.count(fact_old) == 1
edits.append((fact_old, fact_new))

# 3. main(): the optional review part
main_old = '    write("61-mutation-table.md", "### Hand-made changes by task\\n\\n" + render_mutations(final, results))\n'
main_new = main_old + '    if (DATA / "review.json").is_file():\n        write("62-review.md", render_review(load_json(DATA / "review.json")))\n'
assert text.count(main_old) == 1
edits.append((main_old, main_new))

for old, new in edits:
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)
bp.write_text(text, encoding="utf-8")

# ---------------------------------------------------------------- the evidence template
tp = P2 / "assembly" / "templates" / "60-evidence.tpl.md"
t = tp.read_text(encoding="utf-8")
start = t.index("- **The tool, once.**")
assert t.count("- **The tool, once.**") == 1
assert t[start:].rstrip("\n").count("\n") == 0, "the bullet must be the last line of the template"
t = t[:start] + "{{mutation_tool_bullet}}\n"
tp.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- assemble.sh
sh = P2 / "assemble.sh"
s = sh.read_text(encoding="utf-8")
old = '''parts+=(
  "$here/assembly/generated/60-evidence.md"
  "$here/assembly/generated/61-mutation-table.md"
  "$here/assembly/generated/70-decisions.md"
'''
new = '''parts+=(
  "$here/assembly/generated/60-evidence.md"
  "$here/assembly/generated/61-mutation-table.md"
)
# the review part exists once the plan has been reviewed (assembly/data/review.json)
if [ -f "$here/assembly/generated/62-review.md" ]; then
  parts+=("$here/assembly/generated/62-review.md")
fi
parts+=(
  "$here/assembly/generated/70-decisions.md"
'''
assert s.count(old) == 1
sh.write_text(s.replace(old, new), encoding="utf-8")
print("patched build_parts.py, 60-evidence.tpl.md, assemble.sh")
