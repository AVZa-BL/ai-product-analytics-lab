"""Rewrite the '# copy / same / adapted' header of a file derived from the heavy slice 1 tree."""
import re, sys, textwrap, pathlib

root = pathlib.Path(sys.argv[1])
for path in sorted((root / "src").rglob("*.py")):
    lines = path.read_text(encoding="utf-8").split("\n")
    if not lines or not lines[0].startswith("# copy: "):
        continue
    origin = lines[0][len("# copy: "):].replace("analyst-iv/src/analyst_iv/", "")
    same, adapted, i = [], [], 1
    while i < len(lines) and lines[i].startswith(("# same:", "# adapted:")):
        names = [t.split("=")[0] for t in lines[i].split(":", 1)[1].split()]
        (same if lines[i].startswith("# same:") else adapted).extend(names)
        i += 1
    out = [f"# Origin: slice 1's {origin} as its plan tree wrote it (commit d9a6907; not on main)."]
    for label, names in (("Kept as written there", same), ("Adapted here", adapted)):
        if names:
            text = f"{label}: {', '.join(names)}."
            out += textwrap.wrap(text, width=98, initial_indent="# ", subsequent_indent="# ")
    path.write_text("\n".join(out + lines[i:]), encoding="utf-8")
    print("rewrote", path.relative_to(root), "->", len(out), "header lines")
