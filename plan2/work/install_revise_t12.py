"""Install the revision of T12 (made in the private copy work/revise-t12) into the live sandbox and the live sections.

Dry run by default; `--apply` writes. Why it is safe to copy files over instead of merging them: no writer is running (the build is held, work/HOLD
exists), the live project is the private project as it was when the revision started, and every live file that the revision changed is checked
against the era snapshot (work/era/T12, sha256) before anything is written.

What it does with --apply, in this order (every overwritten live file is first copied to work/patches/t12-revision-backup/ with its relative path):
  1. project files (src, tests, ...) that differ between the private project and the live project: copied private -> live. A changed file that is
     not one of the seven era files (five modules, two test files) needs its path given with --allow PATH, after it has been read.
  2. sections/T12.tpl.md, sections/T12.md, sections/T12.red.txt: copied private -> live (the include path of the red file in the template is rewritten
     from the private folder to the live one if the reviser wrote the private one).
  3. work/T12/mutations.json: copied private -> live (embed.py reads it from the live work folder when T12 is expanded again).
The step "status/T12.result.json" is not here: it is rewritten by work/amend_result_t12.py after the report of the reviser has been read.

`--verify` runs the checks (whole suite and lint in the live project, T12's template expanded again with the live environment and compared with the
installed section, check_sections over T00..T13, check_final --contract, check_coverage) and prints one line per check.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
SC = P2.parent
REPO = Path("/home/user/ai-product-analytics-lab")
CONTRACT = REPO / "analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md"
PRIV = P2 / "work" / "revise-t12"
PRIV_PROJ = PRIV / "sandbox" / "analyst-iv-diagnose"
LIVE_PROJ = P2 / "sandbox" / "analyst-iv-diagnose"
ERA = P2 / "work" / "era" / "T12"
BACKUP = P2 / "work" / "patches" / "t12-revision-backup"
PY = LIVE_PROJ / ".venv" / "bin" / "python"
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}
ERA_FILES = [
    "src/analyst_iv_diagnose/computed_table.py", "src/analyst_iv_diagnose/tables.py", "src/analyst_iv_diagnose/gates.py",
    "src/analyst_iv_diagnose/report.py", "src/analyst_iv_diagnose/diagnose.py",
    "tests/test_ratio_pipeline.py", "tests/test_planted_ratio.py",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project_files(root: Path) -> dict[str, Path]:
    found = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".egg-info")]
        for name in filenames:
            if name.endswith(".pyc"):
                continue
            path = Path(dirpath) / name
            found[str(path.relative_to(root))] = path
    return found


def differences(priv_root: Path, live_root: Path) -> tuple[list[str], list[str], list[str]]:
    priv, live = project_files(priv_root), project_files(live_root)
    changed = sorted(rel for rel in priv if rel in live and sha(priv[rel]) != sha(live[rel]))
    added = sorted(rel for rel in priv if rel not in live)
    removed = sorted(rel for rel in live if rel not in priv)
    return changed, added, removed


def run(cmd: list[str], cwd: Path, env_extra: dict[str, str] | None = None, tail: int = 4, out: Path | None = None) -> int:
    env = dict(os.environ)
    env.update(env_extra or {})
    result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if out is not None:
        out.write_text(result.stdout, encoding="utf-8")
    lines = ((result.stderr if out is not None else result.stdout + result.stderr)).rstrip("\n").splitlines()
    for line in lines[-tail:]:
        print("      " + line)
    return result.returncode


def plan(allow: set[str]) -> tuple[list[str], list[str]]:
    """Returns (files to copy, problems). Problems stop --apply."""
    problems: list[str] = []
    if not (P2 / "work" / "HOLD").is_file():
        problems.append("work/HOLD does not exist: a writer may be running in the live sandbox")
    changed, added, removed = differences(PRIV_PROJ, LIVE_PROJ)
    for rel in ERA_FILES:
        if not (ERA / rel).is_file():
            problems.append(f"era file missing: {rel}")
        elif (LIVE_PROJ / rel).is_file() and sha(LIVE_PROJ / rel) != sha(ERA / rel):
            problems.append(f"the live file {rel} is not the era file: somebody edited it after T12 finished; merge by hand")
    if removed:
        problems.append("files that exist live but not in the private project (the revision must not delete files): " + ", ".join(removed))
    outside = [rel for rel in changed + added if rel not in ERA_FILES and rel not in allow]
    if outside:
        problems.append("changed or new files outside the seven era files (read them, then pass --allow PATH): " + ", ".join(outside))
    return changed + added, problems


def copy_with_backup(src: Path, dst: Path, backup_rel: str) -> None:
    if dst.exists():
        target = BACKUP / backup_rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(dst, target)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def apply(files: list[str]) -> None:
    for rel in files:
        copy_with_backup(PRIV_PROJ / rel, LIVE_PROJ / rel, "project/" + rel)
        print(f"  project  {rel}")
    private_red = str(PRIV / "sections" / "T12.red.txt")
    live_red = str(P2 / "sections" / "T12.red.txt")
    template = (PRIV / "sections" / "T12.tpl.md").read_text(encoding="utf-8")
    if private_red in template:
        template = template.replace(private_red, live_red)
    tmp = P2 / "sections" / "T12.tpl.md.installing"
    tmp.write_text(template, encoding="utf-8")
    copy_with_backup(tmp, P2 / "sections" / "T12.tpl.md", "sections/T12.tpl.md")
    tmp.unlink()
    print("  section  sections/T12.tpl.md")
    for name in ("T12.md", "T12.red.txt"):
        copy_with_backup(PRIV / "sections" / name, P2 / "sections" / name, "sections/" + name)
        print(f"  section  sections/{name}")
    copy_with_backup(PRIV / "work" / "T12" / "mutations.json", P2 / "work" / "T12" / "mutations.json", "work-T12/mutations.json")
    print("  record   work/T12/mutations.json")


def verify() -> int:
    live_env = {
        "PLAN_SANDBOX": str(P2 / "sandbox"), "PLAN_WORK": str(P2 / "work"), "PLAN_PROJECT": "analyst-iv-diagnose",
        "PLAN_BASELINE": str(P2 / "base"), "PLAN_CONTRACT": str(CONTRACT),
        "PYTHONDONTWRITEBYTECODE": "1", "RUFF_NO_CACHE": "true",
    }
    bad = 0
    print("  whole suite (live project)")
    bad += run([str(PY), "-m", "pytest", "-q", "-p", "no:cacheprovider"], LIVE_PROJ, live_env, tail=3) != 0
    print("  ruff check src tests")
    bad += run([str(PY), "-m", "ruff", "check", "src", "tests"], LIVE_PROJ, live_env, tail=2) != 0
    print("  T12 template expanded again with the live environment == the installed section")
    again = P2 / "work" / "install-t12.again.md"
    rc = run(["python3", str(P2 / "tools" / "embed.py"), str(P2 / "sections" / "T12.tpl.md")], P2, live_env, tail=3, out=again)
    same = again.is_file() and again.read_bytes() == (P2 / "sections" / "T12.md").read_bytes()
    print("      identical" if same and rc == 0 else "      DIFFERENT (rc %d)" % rc)
    bad += not (same and rc == 0)
    print("  check_sections --latest-per-file T00..T13")
    names = [str(P2 / "sections" / f"T{n:02d}.md") for n in range(14)]
    bad += run(["python3", str(P2 / "tools" / "check_sections.py"), "--latest-per-file", *names], P2, live_env, tail=3) != 0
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
    files, problems = plan(set(args.allow))
    print("files to copy private -> live:", ", ".join(files) if files else "none")
    for problem in problems:
        print("PROBLEM:", problem)
    if problems:
        return 2
    if not args.apply:
        print("dry run: nothing written (use --apply)")
        return 0
    if not files:
        print("nothing differs: refusing to install an unchanged private copy")
        return 2
    apply(files)
    print("installed; backups under", BACKUP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
