"""python -m analyst_iv readout --data DIR --experiment-id ID (--spec F | --doc F) --out DIR"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from analyst_iv.documents import ReadError, read_document
from analyst_iv.proposers import DEFAULT_MODEL, AnthropicProposer, ProposerError, ReplayProposer
from analyst_iv.readout import run_readout


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="analyst-iv")
    commands = parser.add_subparsers(dest="command", required=True)
    r = commands.add_parser("readout", help="write a checked readout of one experiment")
    r.add_argument("--data", required=True, help="folder with Referee's three CSV files")
    r.add_argument("--experiment-id", required=True)
    r.add_argument("--spec", help="a Referee spec; without it, --doc files are mapped to one")
    r.add_argument("--doc", action="append", default=[], help="brief, Word file, CSV or image")
    r.add_argument("--as-of", help="when the export was taken (UTC, ISO 8601)")
    r.add_argument("--replay", help="saved model responses; no model is called")
    r.add_argument("--model", default=DEFAULT_MODEL)
    r.add_argument("--out", required=True)
    return parser


def _plain(text: object) -> str:
    """Printable text only: model and document text must not drive the terminal."""
    return "".join(ch if ch.isprintable() else "?" for ch in str(text))


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.spec and args.doc:
        print("analyst-iv: error: give --spec or --doc files, not both", file=sys.stderr)
        return 2
    if Path(args.out).exists() and not Path(args.out).is_dir():
        print("analyst-iv: error: --out is not a folder", file=sys.stderr)
        return 2
    try:
        documents = tuple(read_document(p) for p in args.doc)
        proposer = (ReplayProposer.from_file(args.replay) if args.replay
                    else AnthropicProposer(model=args.model))  # fmt: skip
    except (ReadError, ProposerError) as error:
        print(f"analyst-iv: error: {_plain(error)}", file=sys.stderr)
        return 2
    result = run_readout(data_dir=args.data, experiment_id=args.experiment_id, out_dir=args.out,
                         proposer=proposer, spec_path=args.spec, documents=documents,
                         as_of=args.as_of)  # fmt: skip
    if result.exit_code == 0:
        print(f"analyst-iv: ok. Wrote {args.out}/readout.md")
    else:
        print(f"analyst-iv: {result.status}", file=sys.stderr)
        for line in (result.report.get("message"), *result.report.get("questions", ())):
            if line:
                print(f"  - {_plain(line)}", file=sys.stderr)
        if result.status == "partial":
            report = result.report
            parts = [("Not supported", report["dropped"]),
                     ("Referee blockers the text does not cover", report["uncovered_blockers"])]
            named = " and ".join(f"'{name}'" for name, found in parts if found)
            print(f"  (the readout was written to {args.out}; "
                  f"{'read ' + named if named else 'it has no sentences'})", file=sys.stderr)
    return result.exit_code
