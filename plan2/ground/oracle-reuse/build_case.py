"""Build the REAL ledger of the Tiny Kingdoms case with the built code, the way the plan's rules
harness will (plan note section 3.2: `prepare(case_request(files), CASE_QUOTES)`).

Run:  <ref>/.venv/bin/python -B build_case.py [OUT_JSON]
Default OUT_JSON: data/case_ledger.json next to this file.

What it does
  1. writes the case's files into a temporary folder by running the generator scripts of the built
     tree (tests/case/make_files.py, then gen_retention.py) as a person runs them;
  2. checks the md5 of each file against the sums the built tests pin (tests/test_case_files.py);
  3. builds the premise quotes by `accept_quotes` over the brief's parsed paragraphs (so the
     paragraph numbers are the real ones: the title is paragraph 1, the body paragraph 2);
  4. calls `diagnose.prepare(DiagnoseRequest(...), quotes)` with the roles whose flag the built
     command line has (`build_parser()`), exactly as `case_request(files, needs)` of the harness
     does: a role with no flag is not passed;
  5. writes every entry of the ledger, in ledger order, as
     {id, location, label, value, unit, trust, withheld, family} (+ `text` and `file`, extra).

Nothing is written inside the built tree: the folder of the case is a TemporaryDirectory and
bytecode writing is switched off.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

HERE = Path(__file__).resolve().parent
REF = Path(
    "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/"
    "scratchpad/plan2/ground/ref/analyst-iv-diagnose"
)
SCRIPTS = REF / "tests" / "case"

# The md5 sums that tests/test_case_files.py pins for seed 44 (copied from SUMS there).
PINNED = {
    "breakdown.csv": "12d8cbc24c030d96c4d0f8f0e64b95a8",
    "brief.md": "f8e42482d98fe16eee7efef0c3f85063",
    "changelog.csv": "3549d3595c829879b3857f05db09f8cf",
    "header.md": "3d3b68cbb3688d27e3e3da68359f332a",
    "players.csv": "d1349729fa45f51d284310b9ed180bb2",
    "retention.csv": "3e385243659fa6ccbafc4ee2eada207b",
    "retention6w.csv": "c53522baa00b19423dbc0020c3339d19",
}
# The case's quotes, typed as the harness types them: each is a verbatim snippet of brief
# paragraph 2 (paragraph 1 is the title). The size and the direction are the same snippet.
CASE_ANSWER = {
    "size_quote": "fell 8% week over week",
    "direction_quote": "fell 8% week over week",
    "segment_quote": "iOS looks worst",
    "cause_quote": "the new tutorial that shipped in iOS 3.4 caused it",
    "other_metric_quote": "D1 retention also looks down",
}
# The role -> file of the case's complete file set ("B": every role the case has a file for).
ROLE_FILES = {
    "header": "header.md",
    "brief": "brief.md",
    "breakdown": "breakdown.csv",
    "changelog": "changelog.csv",
    "retention": "retention.csv",
    "players": "players.csv",
}


def write_case_files(folder: Path) -> dict[str, str]:
    """Run the two generator scripts into `folder`; return the md5 of every file written."""
    for script in ("make_files.py", "gen_retention.py"):
        subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / script), str(folder)],
            check=True,
            stdout=subprocess.DEVNULL,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
    return {
        path.name: hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest()
        for path in sorted(folder.iterdir())
    }


def flags_of_the_built_command() -> set[str]:
    """The `--role` flags that the built `diagnose` command has."""
    from analyst_iv_diagnose.cli import build_parser

    parser = build_parser()
    (sub,) = [a for a in parser._actions if a.dest == "command"]  # noqa: SLF001
    return set(sub.choices["diagnose"]._option_string_actions)  # noqa: SLF001


def family_of(location: str) -> str:
    """The first word of a location: the family of a computed entry (`split|metric=...` -> split),
    `paragraph` or `line` for a parsed entry."""
    return location.split("|", 1)[0].split(" ", 1)[0]


def build(folder: Path):
    from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
    from analyst_iv_diagnose.inputs import read_inputs
    from analyst_iv_diagnose.premise import accept_quotes
    from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

    flags = flags_of_the_built_command()
    roles = [role for role in ROLE_FILES if role in ("header", "brief", "breakdown") or f"--{role}" in flags]
    paths = {role: folder / ROLE_FILES[role] for role in roles}
    brief_entries = tuple(read_inputs({"brief": paths["brief"]}).ledger)
    quotes = accept_quotes(json.dumps(CASE_ANSWER), brief_entries)
    request = DiagnoseRequest(
        paths=paths, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS
    )
    return prepare(request, quotes), quotes, roles, sorted(flags)


def main(out_json: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="case-ledger-") as tmp:
        folder = Path(tmp)
        sums = write_case_files(folder)
        if sums != PINNED:
            raise SystemExit(f"the files differ from the pinned sums: {sums}")
        prepared, quotes, roles, flags = build(folder)
        if prepared.questions:
            raise SystemExit(f"the run stopped with questions: {prepared.questions}")
        entries = []
        for entry in prepared.ledger:
            entries.append(
                {
                    "id": entry.id,
                    "location": entry.location,
                    "label": entry.label,
                    "value": entry.value,
                    "unit": entry.unit,
                    "trust": entry.trust,
                    "withheld": entry.withheld,
                    "family": family_of(entry.location) if entry.trust == "computed" else family_of(entry.location),
                    "text": entry.text,
                    "file": entry.file,
                }
            )
    by_family = Counter(e["family"] for e in entries)
    by_trust = Counter(e["trust"] for e in entries)
    payload = {
        "about": (
            "The real ledger of the case, built by diagnose.prepare of the built tree (T17) with the "
            "premise quotes of the harness. Entries in ledger order. `family` is the first word of "
            "the location (`paragraph` and `line` are parsed entries, not one of the eighteen "
            "families of contract 3.4)."
        ),
        "roles_passed": roles,
        "command_flags_seen": flags,
        "file_md5": sums,
        "premise_quotes": {
            "size": quotes.size,
            "direction": quotes.direction,
            "segment": quotes.segment,
            "cause": quotes.cause,
            "other_metric": quotes.other_metric,
            "paragraph_of": quotes.paragraph_of,
        },
        "entries_total": len(entries),
        "entries_by_family": dict(by_family),
        "entries_by_trust": dict(by_trust),
        "withheld_ids": [e["id"] for e in entries if e["withheld"]],
        "gates": {
            "premise_state": prepared.gates.premise_state,
            "actions": list(prepared.gates.actions),
            "events": len(prepared.gates.events),
        },
        "entries": entries,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {out_json}: {len(entries)} entries")
    for family, count in by_family.items():
        print(f"  {family}: {count}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data" / "case_ledger.json")
