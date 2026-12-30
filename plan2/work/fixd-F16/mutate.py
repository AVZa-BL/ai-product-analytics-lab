"""Hand-made changes to tests/test_independence.py and to the tree, each on a private copy."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
S = P2 / "sandbox2/analyst-iv-diagnose"
W = P2 / "work/fixd-F16/mut"
PY = S / ".venv/bin/python"

# (label, file, old, new)  - a change to the test file or to the tree
TEST_MUTANTS = [
    ("mentions: letter case no longer ignored", "tests/test_independence.py",
     "re.search(pattern.encode(), data, re.IGNORECASE)", "re.search(pattern.encode(), data)"),
    ("needle: a space or other white space no longer allowed", "tests/test_independence.py",
     'r"[\\s_-]?"', 'r"[_-]?"'),
    ("needle: an underscore no longer allowed", "tests/test_independence.py",
     'r"[\\s_-]?"', 'r"[\\s-]?"'),
    ("needle: a hyphen no longer allowed", "tests/test_independence.py",
     'r"[\\s_-]?"', 'r"[\\s_]?"'),
    ("needle: a separator is required (two words run together are not seen)", "tests/test_independence.py",
     'r"[\\s_-]?"', 'r"[\\s_-]"'),
    ("files_under reads only .py files", "tests/test_independence.py",
     'folder.rglob("*") if path.is_file()', 'folder.rglob("*.py") if path.is_file()'),
    ("files_under no longer leaves out compiled files", "tests/test_independence.py",
     ' and "__pycache__" not in path.parts', ''),
    ("lab scan reads the code of tests only, as before", "tests/test_independence.py",
     "LAB_FILES = [*SRC, *TEST_FILES, PYPROJECT", "LAB_FILES = [*SRC, *TESTS, PYPROJECT"),
    ("names: `import analyst_iv.x` not read", "tests/test_independence.py",
     "if isinstance(node, ast.Import):\n            found |= {\n                alias.name for alias in node.names if alias.name.split(\".\")[0] == \"analyst_iv\"\n            }",
     "if isinstance(node, ast.Import):\n            found |= set()"),
    ("names: only modules compared, not names", "tests/test_independence.py",
     "return not slice_1_names(path) <= allowed",
     "return not {n.rsplit('.', 1)[0] for n in slice_1_names(path)} <= {'analyst_iv', 'analyst_iv.proposers'}"),
    ("names: only the top level of a file read", "tests/test_independence.py",
     "for node in ast.walk(ast.parse(path.read_text(encoding=\"utf-8\"))):\n        if isinstance(node, ast.Import):\n            found",
     "for node in ast.parse(path.read_text(encoding=\"utf-8\")).body:\n        if isinstance(node, ast.Import):\n            found"),
    ("names: the names of the package root not read (each counted as __version__)", "tests/test_independence.py",
     'found |= {f"{node.module}.{alias.name}" for alias in node.names}',
     'found |= {f"{node.module}.{alias.name}" if node.module != "analyst_iv" else "analyst_iv.__version__" for alias in node.names}'),
    ("names: the names of proposers not read (each counted as Proposer)", "tests/test_independence.py",
     'found |= {f"{node.module}.{alias.name}" for alias in node.names}',
     'found |= {f"{node.module}.{alias.name}" if node.module != "analyst_iv.proposers" else "analyst_iv.proposers.Proposer" for alias in node.names}'),
    ("names: the nine lose one (text_block)", "tests/test_independence.py",
     '        "analyst_iv.proposers.text_block",\n', ''),
    ("names: a tenth added to the nine (Tenth)", "tests/test_independence.py",
     '        "analyst_iv.proposers.text_block",\n', '        "analyst_iv.proposers.text_block",\n        "analyst_iv.ledger.Ledger",\n'),
]

# changes to the tree: (label, file, text appended to it, or a new file's whole text)
TREE_MUTANTS = [
    ("tree: a tenth name imported in src (from a module of slice 1)", "src/analyst_iv_diagnose/errors.py",
     "\nfrom analyst_iv.ledger import Ledger as _Tenth  # noqa: F401\n"),
    ("tree: a tenth name imported lazily in src", "src/analyst_iv_diagnose/errors.py",
     "\n\ndef _lazy():\n    from analyst_iv.documents import Document  # noqa: F401\n"),
    ("tree: a tenth name of proposers imported in src", "src/analyst_iv_diagnose/errors.py",
     "\nfrom analyst_iv.proposers import Tenth  # noqa: F401\n"),
    ("tree: slice 1's module imported whole in a test", "tests/test_hostile.py",
     "import analyst_iv.documents  # noqa: F401\n"),
    ("tree: slice 1's module imported as a name in a test", "tests/test_hostile.py",
     "from analyst_iv import proposers  # noqa: F401\n"),
    ("tree: the lab named in tests/data, capitals and a space", "tests/data/_hostile.json",
     '{"note": "Analytics' + ' Lab"}\n'),
    ("tree: the lab named in tests/data, underscore", "tests/data/_hostile.json",
     '{"note": "analytics' + '_lab"}\n'),
    ("tree: the lab named in tests/data, hyphen", "tests/data/_hostile.json",
     '{"note": "analytics' + '-lab"}\n'),
    ("tree: the lab named in tests/replays, no separator", "tests/replays/_hostile.json",
     '{"note": "Analytics' + 'Lab"}\n'),
    ("tree: the lab named in a test file", "tests/test_hostile.py",
     '# Analytics' + ' Lab\n'),
    ("tree: the lab named in the README, capitals", "README.md",
     "\nBuilt beside the ANALYTICS" + "-LAB.\n"),
    ("tree: the lab named in pyproject.toml", "pyproject.toml",
     "\n# analytics" + "_lab\n"),
]


def fresh() -> Path:
    if W.exists():
        shutil.rmtree(W)
    W.mkdir(parents=True)
    for name in ("src", "tests"):
        shutil.copytree(S / name, W / name, ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
    for name in ("pyproject.toml", "README.md"):
        shutil.copy(S / name, W / name)
    return W

def run(extra: str = "tests/test_independence.py") -> tuple[int, str]:
    done = subprocess.run([str(PY), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x" if False else "-q", extra],
                          cwd=W, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"})
    failed = re.findall(r"^FAILED (\S+)", done.stdout, re.M)
    return done.returncode, "; ".join(f.split("::", 1)[1] for f in failed) or done.stdout.strip().splitlines()[-1]

def main() -> None:
    results = []
    for label, rel, old, new in TEST_MUTANTS:
        fresh()
        path = W / rel
        text = path.read_text(encoding="utf-8")
        if text.count(old) < 1:
            print("NO MATCH", label); results.append((label, None, "no match")); continue
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        code, what = run()
        results.append((label, code != 0, what))
        print(("CAUGHT " if code != 0 else "MISSED ") + label + " :: " + what[:300], flush=True)
    for label, rel, text in TREE_MUTANTS:
        fresh()
        path = W / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(text)
        code, what = run()
        results.append((label, code != 0, what))
        print(("CAUGHT " if code != 0 else "MISSED ") + label + " :: " + what[:300], flush=True)
    (W.parent / "mut_results.json").write_text(json.dumps(results, indent=1))

if __name__ == "__main__":
    main()
