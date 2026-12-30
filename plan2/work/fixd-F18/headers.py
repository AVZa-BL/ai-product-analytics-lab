"""Rewrite the origin headers of the 22 derived files of the sandbox (group F18).

    python3 -I headers.py [--check]

For every file: the first sentence of the header names the block of slice 1's plan that the file
comes from (path and lines); the six files named by the lead and ledger.py also get their own
lists. Everything else in a header is left as it is.
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

P2 = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
SANDBOX = P2 / "sandbox2/analyst-iv-diagnose"
BLOCKS = json.loads((P2 / "work/fixd-F18/blocks.json").read_text())
PLAN = "analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md"
COMMIT = "(commit d9a6907; not on main)"

# the file of this project -> the key of its slice 1 block in blocks.json
FILES = {
    "src/analyst_iv_diagnose/cli.py": "src/analyst_iv/cli.py",
    "src/analyst_iv_diagnose/draft.py": "src/analyst_iv/draft.py",
    "src/analyst_iv_diagnose/errors.py": "src/analyst_iv/errors.py",
    "src/analyst_iv_diagnose/fence.py": "src/analyst_iv/fence.py",
    "src/analyst_iv_diagnose/figures.py": "src/analyst_iv/figures.py",
    "src/analyst_iv_diagnose/inputs.py": "src/analyst_iv/inputs.py",
    "src/analyst_iv_diagnose/ledger.py": "src/analyst_iv/ledger.py",
    "src/analyst_iv_diagnose/problems.py": "src/analyst_iv/problems.py",
    "src/analyst_iv_diagnose/quotes.py": "src/analyst_iv/mapping.py",
    "src/analyst_iv_diagnose/readers/table.py": "src/analyst_iv/readers/csv.py",
    "src/analyst_iv_diagnose/readers/text.py": "src/analyst_iv/readers/text.py",
    "src/analyst_iv_diagnose/repair.py": "src/analyst_iv/repair.py",
    "src/analyst_iv_diagnose/report.py": "src/analyst_iv/report.py",
    "src/analyst_iv_diagnose/tables.py": "src/analyst_iv/report.py",
    "src/analyst_iv_diagnose/verify.py": "src/analyst_iv/verify.py",
    "src/analyst_iv_diagnose/verify_claims.py": "src/analyst_iv/verify_claims.py",
    "src/analyst_iv_diagnose/verify_evidence.py": "src/analyst_iv/verify_evidence.py",
    "src/analyst_iv_diagnose/verify_figures.py": "src/analyst_iv/verify_figures.py",
    "src/analyst_iv_diagnose/vocab.py": "src/analyst_iv/vocab.py",
    "tests/blanks.py": "tests/blanks.py",
    "tests/conftest.py": "tests/conftest.py",
    "tests/test_independence.py": "tests/test_independence.py",
}

READOUT = (
    "the readout of an A/B test: Referee's verdict, its effect notes, the ship wording and the counts"
)

# Lists of the files that get new Left out / New lines: file -> {label: text}; the label order is kept.
# A label that is not named keeps its line(s) of today.
OVERRIDES: dict[str, dict[str, str]] = {
    "src/analyst_iv_diagnose/draft.py": {
        "Adapted here": (
            "SECTIONS, _NONE, draft_schema, Sentence, _sentence, parse_report, check_sizes, "
            "_SYSTEM, build_request, _FIELDS, _RULES."
        ),
        "Left out here": (
            "Section, Label, LABELS, Claim, CLAIMS, MAX_SENTENCES, MAX_SENTENCE_CHARS, MAX_CITES, "
            "_fields, DRAFT_SCHEMA, _estimate_lines, _gate_lines (the sections, labels and claims of "
            "slice 1's readout; its three caps, which `parameters.py` holds here; the schema of "
            "every action; and its prompt blocks on the estimate and on the gates)."
        ),
        "New here": "every other definition.",
    },
    "src/analyst_iv_diagnose/inputs.py": {
        "Left out here": (
            "_MAX_CHARACTERS, _MAX_IMAGES, _SMALLER, _check_amount (slice 1's caps on the facts, "
            "the characters and the pictures of one run, and its advice for a picture that is too "
            "large)."
        ),
        "New here": "every other definition.",
    },
    "src/analyst_iv_diagnose/ledger.py": {
        "Left out here": (
            "MAX_FACTS, place, short_label, sentences, _LABEL_EDGE, _LABEL_CHARS, _SENTENCE_END "
            "(no module of slice 2 reads them)."
        ),
    },
    "src/analyst_iv_diagnose/quotes.py": {
        "Left out here": (
            "scrubbed, sentences_holding, 96 other definitions (the rest of slice 1's mapping "
            "stage: the model's map of the files of an experiment, with its schema, prompt, answer "
            "parser and checks, and the rules for randomisation, time, counts and metrics that "
            "those checks apply)."
        ),
        "New here": "none.",
    },
    "src/analyst_iv_diagnose/readers/table.py": {
        "Left out here": (
            "MAX_TABLE_ROWS, MAX_TABLE_COLUMNS, SAMPLE_ROWS, ID_COLUMNS, _NOT_COMPARED, "
            "_LISTED_COLUMNS, CsvRead, read_csv, _has_id_column, _check_size, _dataset, "
            "dataset_text, _cells (the caps on rows and columns, the per-player file and the "
            "facts that slice 1 made of a table)."
        ),
        "New here": "every other definition.",
    },
    "src/analyst_iv_diagnose/report.py": {
        "Adapted here": (
            "REPORT_VERSION, OUTPUT_NAMES, render_markdown, _headline, _inputs, _mapping, "
            "_questions, _entry, _sentence, _sentences, _attempt_line, _provenance, "
            "_attempts_json, _dropped_json, _gates_json, render_json, missing_blockers, "
            "write_outputs, _CUT."
        ),
        "Left out here": (
            f"53 other definitions (ten of them are in `tables.py` here: the escaping of a text, "
            f"the word `withheld` with its reason and the lines of the sentences that are not "
            f"supported; the others are {READOUT}, which no module here holds)."
        ),
        "New here": "every other definition.",
    },
    "src/analyst_iv_diagnose/tables.py": {
        "Adapted here": (
            "_MARKS, _controls, _withheld, code_span (was _code), not_supported "
            "(was _not_supported)."
        ),
        "Left out here": (
            f"65 other definitions (the rest of slice 1's report.py: those that `report.py` "
            f"here keeps or adapts, and {READOUT}, which no module here holds)."
        ),
        "New here": "every other definition.",
    },
}

LABELS = ("Kept as written there", "Adapted here", "Left out here", "New here")


def wrap(text: str) -> list[str]:
    lines = textwrap.wrap(text, width=98, break_long_words=False, break_on_hyphens=False)
    return [f"# {line}" for line in lines]


def split_header(source: str) -> tuple[list[str], list[str]]:
    lines = source.split("\n")
    n = 0
    while n < len(lines) and lines[n].startswith("#"):
        n += 1
    return lines[:n], lines[n:]


def origin_sentence(head_lines: list[str]) -> tuple[str, str]:
    """The first sentence of the header (rewritten) and the rest of the header text, joined."""
    text = " ".join(line[1:].strip() for line in head_lines)
    marker = COMMIT
    at = text.index(marker) + len(marker)
    first, rest = text[:at], text[at:]
    assert first.startswith("Origin: slice 1's "), first
    return first, rest.lstrip(". ").strip()


def new_origin(first: str, block: dict) -> str:
    path = "analyst-iv/" + block["rel"]
    return (
        f"{first}: the block `{path}`, lines {block['first']} to {block['last']} of `{PLAN}`."
    )


def rebuild(rel: str, source: str) -> str:
    head, body = split_header(source)
    first, rest = origin_sentence(head)
    key = FILES[rel]
    block = dict(BLOCKS[key], rel=key)
    out = wrap(new_origin(first, block))
    # the rest of the header: either the lines of today, or the lines of the override
    if rel == "tests/test_independence.py":
        # a prose header: two sentences that start with a label, each on its own lines
        for sentence in rest.replace(". Adapted here:", ".\nAdapted here:").split("\n"):
            out += wrap(sentence)
    else:
        remaining = head[1:]
        # drop the lines of the first sentence's tail when the first sentence ended on a later line
        # (not the case for the 21 files with an origin line of one line)
        assert head[0].rstrip().endswith("main)."), head[0]
        over = OVERRIDES.get(rel, {})
        if over:
            current = {}
            label = None
            for line in remaining:
                text = line[1:].strip()
                for candidate in LABELS:
                    if text.startswith(candidate + ":"):
                        label = candidate
                        current[label] = text[len(candidate) + 1 :].strip()
                        break
                else:
                    if label is None:
                        raise SystemExit(f"{rel}: a header line before the first label: {line}")
                    current[label] += " " + text
            current.update(over)
            for label in LABELS:
                if label in current:
                    out += wrap(f"{label}: {current[label]}")
        else:
            out += remaining
    return "\n".join(out + body)


def main() -> int:
    check = "--check" in sys.argv
    changed = 0
    for rel in FILES:
        path = SANDBOX / rel
        source = path.read_text()
        new = rebuild(rel, source)
        if new != source:
            changed += 1
            if not check:
                path.write_text(new)
        if any(len(line) > 100 for line in new.split("\n")[:20] if line.startswith("#")):
            print("TOO LONG", rel)
    print(f"{changed} files {'would change' if check else 'changed'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
