"""Make every statement about the mutation tool follow data/mutation.json (run) or its absence (not run)."""
import sys
from pathlib import Path

P2 = Path(sys.argv[1])
bp = P2 / "assembly" / "build_parts.py"
t = bp.read_text(encoding="utf-8")

# 1. facts function, before compute_facts
anchor = "def compute_facts(final: dict, results: dict[str, dict], integration: dict, owner: dict) -> dict[str, str]:\n"
assert t.count(anchor) == 1
func = '''def mutation_facts(mutations_total: str, mutations_uncaught: str) -> dict[str, str]:
    """The sentences of the owner's box, the glossary and the limits that speak of the repository's mutation tool: one set of
    wordings when data/mutation.json exists (the tool was run, and its summary sentence is typed there once), another when it does not."""
    path = DATA / "mutation.json"
    by_hand = (
        f"By hand, {mutations_total} small changes were made to the code during the build and {mutations_uncaught} are refused by no test "
        "(see [*Mutation evidence*](#mutation-evidence))."
    )
    if path.is_file():
        run = json.loads(path.read_text(encoding="utf-8"))
        if not run.get("summary"):
            die(f"{path.name} has no summary")
        return {
            "mutation_tool_owner": f"**The mutation tool** of the repository was run once on this package, after the fixes of the review: {run['summary'].strip()} {by_hand}",
            "mutation_tool_yours": "",
            "mutation_tool_glossary": "It was run once on this project (see *Mutation evidence*).",
            "mutation_tool_limit": "the result of the mutation tool",
        }
    return {
        "mutation_tool_owner": (
            f"**The mutation tool** of the repository has not been run on this package. {by_hand} "
            "Whoever merges decides whether to run the tool first (recommended, not required) and tells you the result."
        ),
        "mutation_tool_yours": "; decide on the mutation tool if you merge",
        "mutation_tool_glossary": "It has not been run on this project (see *Mutation evidence*).",
        "mutation_tool_limit": "the run of the mutation tool that was not made",
    }


'''
t = t.replace(anchor, func + anchor)

# 2. the facts dict: add the four after mutations_uncaught
old = '        "mutations_uncaught": str(sum(1 for m in mutations if not m["caught"])),\n'
assert t.count(old) == 1
new = old + '        **mutation_facts(n(len(mutations)), str(sum(1 for m in mutations if not m["caught"]))),\n'
t = t.replace(old, new)

# 3. the summary key of mutation.json is required by mutation_tool_bullet too
old = '        for key in ("paragraph", "commands"):\n'
assert t.count(old) == 1
t = t.replace(old, '        for key in ("paragraph", "summary", "commands"):\n')
bp.write_text(t, encoding="utf-8")

# ---- templates
def sub(name, old, new):
    p = P2 / "assembly" / "templates" / name
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (name, old[:50])
    p.write_text(s.replace(old, new), encoding="utf-8")

sub("12-for-the-owner.tpl.md",
    "**The mutation tool** of the repository has not been run on this package. By hand, {{mutations_total}} small changes were made to the code during the build and {{mutations_uncaught}} are refused by no test (see [*Mutation evidence*](#mutation-evidence)). Whoever merges decides whether to run the tool first (recommended, not required) and tells you the result.",
    "{{mutation_tool_owner}}")
sub("12-for-the-owner.tpl.md",
    "answer the open questions, if any; decide on the mutation tool if you merge.",
    "answer the open questions, if any{{mutation_tool_yours}}.")
sub("24-glossary.tpl.md",
    "It has not been run on this project (see *Mutation evidence*).",
    "{{mutation_tool_glossary}}")
sub("80-not-verified.tpl.md",
    "and the run of the mutation tool that was not made are under *Mutation evidence*.",
    "and {{mutation_tool_limit}} are under *Mutation evidence*.")
print("patched build_parts.py and three templates")
