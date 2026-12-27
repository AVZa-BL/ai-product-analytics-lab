"""Install the revision of T14 (made in the private copy work/revise-t14) into the live sandbox and the live sections.

Dry run by default; `--apply` writes. Unlike the installer of T12 this one runs while the build goes on (T15 and later tasks write into the live
sandbox), so it never looks at what the live project holds besides the files that the revision changed:
  * the files that the revision changed are those of the private project that differ from the era snapshot work/era/T14 (the project as T14 left it,
    read only), plus the ones it added; a file that the snapshot has and the private project has not is a deletion and stops the install;
  * every file that the revision changed must still be, in the live project, byte for byte the era file (nobody has edited it since): otherwise the install
    stops and the two edits are merged by hand; a file that the revision added must not exist live;
  * a changed file outside the expected set (decompose.py, diagnose.py, computed_table.py, rank.py, tests/test_rank.py) needs --allow PATH after it has been read.
Every overwritten live file is first copied to work/patches/t14-revision-backup/ with its relative path.
What it installs, in this order: the project files (private -> live); sections/T14.tpl.md (the include path of the red file rewritten from the private folder to
the live one), sections/T14.md and sections/T14.red.txt; work/T14/mutations.json and work/T14/mutations_t14.py (the record and the catalogue the section is made from).
The records (final.json, status/T14.result.json) are not touched here: work/amend_final_t14.py and work/amend_result_t14w.py do that after the report of the reviser has been read.

`--verify` runs the checks that are meaningful while the build goes on: the whole suite and the linter in the live project (a failure may be the unfinished work of the
next writer: read it), check_sections over the sections of the tasks that have a result, check_final --contract and check_coverage.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
REPO = Path("/home/user/ai-product-analytics-lab")
CONTRACT = REPO / "analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
PRIV = P2 / "work" / "revise-t14"
PRIV_PROJ = PRIV / "sandbox" / "analyst-iv-diagnose"
LIVE_PROJ = P2 / "sandbox" / "analyst-iv-diagnose"
ERA = P2 / "work" / "era" / "T14"
BACKUP = P2 / "work" / "patches" / "t14-revision-backup"
PY = LIVE_PROJ / ".venv" / "bin" / "python"
TREES = ("src", "tests")
EXPECTED = {
    "src/analyst_iv_diagnose/decompose.py", "src/analyst_iv_diagnose/diagnose.py", "src/analyst_iv_diagnose/computed_table.py",
    "src/analyst_iv_diagnose/rank.py", "tests/test_rank.py",
}
SKIP = {"__pycache__", ".pytest_cache", ".ruff_cache"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files(root: Path) -> dict[str, Path]:
    found = {}
    for tree in TREES:
        for dirpath, dirnames, filenames in os.walk(root / tree):
            dirnames[:] = [d for d in dirnames if d not in SKIP]
            for name in filenames:
                if not name.endswith(".pyc"):
                    path = Path(dirpath) / name
                    found[str(path.relative_to(root))] = path
    return found


def plan(allow: set[str]) -> tuple[list[str], list[str]]:
    """Returns (the files to copy private -> live, the problems). Problems stop --apply."""
    problems: list[str] = []
    priv, era = files(PRIV_PROJ), files(ERA)
    changed = sorted(rel for rel in priv if rel in era and sha(priv[rel]) != sha(era[rel]))
    added = sorted(rel for rel in priv if rel not in era)
    removed = sorted(rel for rel in era if rel not in priv)
    if removed:
        problems.append("files of the era that the private project lacks (the revision must not delete files): " + ", ".join(removed))
    for rel in changed:
        live = LIVE_PROJ / rel
        if not live.is_file():
            problems.append(f"the live file {rel} does not exist")
        elif sha(live) != sha(era[rel]):
            problems.append(f"the live file {rel} is no longer the era file: somebody edited it after T14 finished; merge by hand")
    for rel in added:
        if (LIVE_PROJ / rel).exists():
            problems.append(f"the live project already has the file {rel} that the revision adds")
    outside = [rel for rel in changed + added if rel not in EXPECTED and rel not in allow]
    if outside:
        problems.append("changed or new files outside the expected set (read them, then pass --allow PATH): " + ", ".join(outside))
    for need in ("sections/T14.tpl.md", "sections/T14.md", "sections/T14.red.txt"):
        if not (PRIV / need).is_file():
            problems.append(f"the private {need} does not exist")
    if not (PRIV / "work" / "T14" / "mutations.json").is_file():
        problems.append("the private work/T14/mutations.json does not exist")
    return changed + added, problems


def copy_with_backup(src: Path, dst: Path, backup_rel: str) -> None:
    if dst.exists():
        target = BACKUP / backup_rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(dst, target)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def apply(rels: list[str]) -> None:
    for rel in rels:
        copy_with_backup(PRIV_PROJ / rel, LIVE_PROJ / rel, "project/" + rel)
        print(f"  project  {rel}")
    private_red = str(PRIV / "sections" / "T14.red.txt")
    live_red = str(P2 / "sections" / "T14.red.txt")
    template = (PRIV / "sections" / "T14.tpl.md").read_text(encoding="utf-8")
    if private_red in template:
        template = template.replace(private_red, live_red)
    tmp = P2 / "sections" / "T14.tpl.md.installing"
    tmp.write_text(template, encoding="utf-8")
    copy_with_backup(tmp, P2 / "sections" / "T14.tpl.md", "sections/T14.tpl.md")
    tmp.unlink()
    print("  section  sections/T14.tpl.md")
    for name in ("T14.md", "T14.red.txt"):
        copy_with_backup(PRIV / "sections" / name, P2 / "sections" / name, "sections/" + name)
        print(f"  section  sections/{name}")
    copy_with_backup(PRIV / "work" / "T14" / "mutations.json", P2 / "work" / "T14" / "mutations.json", "work-T14/mutations.json")
    print("  record   work/T14/mutations.json")
    catalogue = PRIV / "work" / "T14" / "mutations_t14.py"
    if catalogue.is_file():
        copy_with_backup(catalogue, P2 / "work" / "T14" / "mutations_t14.py", "work-T14/mutations_t14.py")
        print("  record   work/T14/mutations_t14.py")


def run(cmd: list[str], cwd: Path, env_extra: dict[str, str] | None = None, tail: int = 4) -> int:
    env = dict(os.environ)
    env.update(env_extra or {})
    result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    for line in (result.stdout + result.stderr).rstrip("\n").splitlines()[-tail:]:
        print("      " + line)
    return result.returncode


def verify() -> int:
    live_env = {
        "PLAN_SANDBOX": str(P2 / "sandbox"), "PLAN_WORK": str(P2 / "work"), "PLAN_PROJECT": "analyst-iv-diagnose",
        "PLAN_BASELINE": str(P2 / "base"), "PLAN_CONTRACT": str(CONTRACT),
        "PYTHONDONTWRITEBYTECODE": "1", "RUFF_NO_CACHE": "true",
    }
    bad = 0
    print("  whole suite (live project; a failure may be the next writer's unfinished work)")
    bad += run([str(PY), "-m", "pytest", "-q", "-p", "no:cacheprovider"], LIVE_PROJ, live_env, tail=3) != 0
    print("  ruff check src tests")
    bad += run([str(PY), "-m", "ruff", "check", "src", "tests"], LIVE_PROJ, live_env, tail=2) != 0
    done = sorted(p.name.split(".")[0] for p in (P2 / "status").glob("T*.result.json"))
    print(f"  check_sections --latest-per-file {done[0]}..{done[-1]} (the sections of the tasks that have a result)")
    names = [str(P2 / "sections" / f"{t}.md") for t in done]
    bad += run(["python3", str(P2 / "tools" / "check_sections.py"), "--latest-per-file", *names], P2, live_env, tail=6) != 0
    print("  check_final --contract / check_coverage")
    bad += run(["python3", str(P2 / "tools" / "check_final.py"), "--contract", "final.json"], P2, live_env, tail=1) != 0
    bad += run(["python3", str(P2 / "tools" / "check_coverage.py"), "final.json"], P2, live_env, tail=1) != 0
    print("verify: %s" % ("all checks passed" if not bad else f"{bad} check(s) FAILED"))
    return 1 if bad else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--allow", action="append", default=[], metavar="PATH")
    args = parser.parse_args()
    if args.verify:
        return verify()
    rels, problems = plan(set(args.allow))
    print("files to copy private -> live:", ", ".join(rels) if rels else "none")
    for problem in problems:
        print("PROBLEM:", problem)
    if problems:
        return 2
    if not rels:
        print("nothing differs from the era: refusing to install an unchanged private copy")
        return 2
    if not args.apply:
        print("dry run: nothing written (use --apply)")
        return 0
    apply(rels)
    print("installed; backups under", BACKUP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
