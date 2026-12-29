#!/usr/bin/env python3
"""Build the generated parts of the plan document: assembly/generated/<stem>.md and numbers.json.

usage: build_parts.py [--partial]

assemble.sh runs it without arguments (strict). It imports parts_front.py and parts_close.py (each defines PARTS,
a dict from a part stem to a function f(ctx) -> Markdown), builds ctx with common.make_ctx(), calls the functions in
the order of assemble.sh, checks every text with common.part_problems (scratch paths, placeholder wording, process
wording, contract numbers, replay and marker hazards) and writes the parts with exactly one final newline.

Strict mode fails (exit 1, every problem listed on stderr, nothing written) when a module is missing or raises, when
PARTS holds a stem that assemble.sh does not expect (the list is read from assemble.sh), when an expected stem has no
function (62-review is expected only when assembly/data/review.json exists), when two modules define one stem, when a
part has a problem, when a template of assembly/templates is used by no part, or when a question of
assembly/data/owner_questions.json has no heading of that text in 90-owner-questions. On success it removes the
generated parts that are no longer expected and writes numbers.json (every number used: value, how obtained, parts).

--partial builds what exists, for a writer who tests one module: a missing module is skipped, a missing stem is no error,
the parts that pass are written, numbers go to numbers.partial.json and nothing is removed.
"""

from __future__ import annotations

import importlib
import sys
import traceback

import common  # run as a script: python3 assembly/build_parts.py (its folder is then first on sys.path)

sys.dont_write_bytecode = True

MODULES = ("parts_front", "parts_close")
# The template of an optional part is not read while that part is not built (62-review exists once data/review.json does).
OPTIONAL_TEMPLATES = {"62-review": "close-review"}


def _load(partial: bool, errors: list[str]) -> dict[str, tuple[str, object]]:
    """stem -> (module name, function) over every module, with the problems of the modules put in `errors`."""
    found: dict[str, tuple[str, object]] = {}
    for name in MODULES:
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError as exc:
            if exc.name == name and partial:
                print(f"build_parts: {name} does not exist yet, skipped (--partial)")
                continue
            errors.append(f"{name}: {exc}" if exc.name != name else f"{name}.py is missing")
            continue
        except Exception:  # noqa: BLE001 - any failure of a writer's module is reported with its traceback
            errors.append(f"{name}: import failed\n{traceback.format_exc()}")
            continue
        parts = getattr(module, "PARTS", None)
        if not isinstance(parts, dict) or not all(isinstance(k, str) and callable(v) for k, v in parts.items()):
            errors.append(f"{name}: PARTS must be a dict from a stem (str) to a function of ctx")
            continue
        for stem, fn in parts.items():
            if stem in found:
                errors.append(f"part {stem} is defined by both {found[stem][0]} and {name}")
            found[stem] = (name, fn)
    return found


def _check_owner_questions(texts: dict[str, str], errors: list[str]) -> None:
    if "90-owner-questions" not in texts or not common.OWNER_QUESTIONS.exists():
        return
    try:
        questions = common.load_owner_questions()
    except Exception as exc:  # noqa: BLE001
        errors.append(f"owner_questions.json: {exc}")
        return
    headings = {text.strip() for _, text, _ in common.heading_anchors(texts["90-owner-questions"])}
    errors.extend(f"90-owner-questions has no heading {q['heading']!r} (owner_questions.json {q['id']})"
                  for q in questions if q["heading"] not in headings)


def main(argv: list[str]) -> int:
    if any(a != "--partial" for a in argv):
        print(__doc__, file=sys.stderr)
        return 2
    partial = "--partial" in argv
    errors: list[str] = []
    expected = common.expected_parts()
    optional = {s for s, needs in common.OPTIONAL_PARTS.items() if not needs.exists()}
    ctx = common.make_ctx()
    functions = _load(partial, errors)

    for stem in sorted(set(functions) - set(expected)):
        hint = " (00-title is written by hand in assembly/parts/)" if stem == "00-title" else ""
        errors.append(f"part {stem} is not a part that assemble.sh expects{hint}; expected: {expected}")
    if not partial:
        errors.extend(f"part {stem} has no function in {' or '.join(MODULES)}"
                      for stem in expected if stem not in optional and stem not in functions)

    texts: dict[str, str] = {}
    for stem in expected:
        if stem not in functions or stem in optional:
            continue
        ctx.current = stem
        try:
            text = functions[stem][1](ctx)
        except Exception:  # noqa: BLE001 - reported with its traceback; the other parts are still tried
            errors.append(f"part {stem} raised\n{traceback.format_exc()}")
            continue
        finally:
            ctx.current = None
        if not isinstance(text, str) or not text.strip():
            errors.append(f"part {stem} returned {'an empty text' if isinstance(text, str) else type(text).__name__}")
            continue
        problems = common.part_problems(stem, text)
        if problems:
            errors.extend(problems)
            continue
        for n, ref in common.planning_refs(text):
            print(f"build_parts: warning: {stem}: line {n}: {ref!r} is a planning file, not in the repository", file=sys.stderr)
        texts[stem] = text

    title = common.PARTS_DIR / "00-title.md"
    if title.exists():
        errors.extend(common.part_problems("00-title", title.read_text(encoding="utf-8")))
    _check_owner_questions(texts, errors)
    if not partial:
        waiting = {OPTIONAL_TEMPLATES[s] for s in optional if s in OPTIONAL_TEMPLATES}
        errors.extend(f"template assembly/templates/{p.name} is used by no part (its text is not in the document)"
                      for p in sorted(common.TEMPLATES.glob("*.md"))
                      if p.stem not in ctx.templates_used and p.stem not in waiting)

    if errors and not partial:
        print("build_parts: FAILED, nothing written", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        return 1

    common.GENERATED.mkdir(parents=True, exist_ok=True)
    if not partial:
        for old in common.GENERATED.glob("*.md"):
            if old.stem not in texts:
                old.unlink()
    for stem, text in texts.items():
        common.write_part(stem, text)
    numbers = common.GENERATED / ("numbers.partial.json" if partial else "numbers.json")
    ctx.registry.write(numbers)
    if not partial:
        (common.GENERATED / "numbers.partial.json").unlink(missing_ok=True)
    for e in errors:
        print(f"build_parts: {e}", file=sys.stderr)
    print(f"build_parts: {len(texts)} part(s) written, {len(ctx.registry.entries)} number(s) recorded in {numbers.name}"
          + (f", {len(errors)} problem(s) in the parts not written (--partial)" if errors else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception:  # noqa: BLE001 - the one place where a crash of the machinery itself is made loud
        print("build_parts: FAILED\n" + traceback.format_exc(), file=sys.stderr)
        sys.exit(1)
