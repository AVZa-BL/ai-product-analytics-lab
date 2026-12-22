"""The pipeline: documents, mapping, Referee, ledger, draft, verify, report."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from analyst_iv.documents import Document
from analyst_iv.draft import draft_report
from analyst_iv.ledger import Ledger
from analyst_iv.mapping import map_spec
from analyst_iv.proposers import Proposer, ProposerError
from analyst_iv.referee_bridge import RefereeRefused, ledger_from_report, run_referee
from analyst_iv.report import build_report, render_markdown

EXIT = {"ok": 0, "partial": 1, "needs_answers": 2, "error": 3}


@dataclass(frozen=True, kw_only=True)
class ReadoutResult:
    status: str
    report: dict[str, Any]

    @property
    def exit_code(self) -> int:
        return EXIT[self.status]


def _stop(status: str, message: str, questions: tuple[str, ...] = ()) -> ReadoutResult:
    return ReadoutResult(status=status, report={"status": status, "message": message,
                                                "questions": list(questions)})  # fmt: skip


def _pipeline(*, data_dir: str | Path, experiment_id: str, out_dir: str | Path,
              proposer: Proposer, spec_path: str | Path | None,
              documents: tuple[Document, ...], as_of: str | None) -> ReadoutResult:  # fmt: skip
    out = Path(out_dir)
    mapping_rows: tuple[dict[str, Any], ...] = ()
    if spec_path is None:
        if not documents:
            return _stop("needs_answers", "give --spec, or documents to map to a spec")
        mapped = map_spec(list(documents), proposer)
        if mapped.status != "ok" or mapped.spec_text is None:
            return _stop("needs_answers", "the inputs do not settle the spec", mapped.questions)
        out.mkdir(parents=True, exist_ok=True)
        spec_path = out / "spec.yaml"
        spec_path.write_text(mapped.spec_text, encoding="utf-8")
        mapping_rows = mapped.rows
    referee = run_referee(spec_path, data_dir, experiment_id, as_of)
    ledger = Ledger()
    ledger_from_report(referee, ledger)
    draft = draft_report(ledger, proposer)
    report = build_report(ledger=ledger, draft=draft, mapping_rows=mapping_rows,
                          referee_verdict=referee["verdict"])  # fmt: skip
    out.mkdir(parents=True, exist_ok=True)
    (out / "readout.md").write_text(render_markdown(report), encoding="utf-8")
    (out / "readout.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return ReadoutResult(status=report["status"], report=report)


def run_readout(*, data_dir: str | Path, experiment_id: str, out_dir: str | Path,
                proposer: Proposer, spec_path: str | Path | None = None,
                documents: tuple[Document, ...] = (),
                as_of: str | None = None) -> ReadoutResult:  # fmt: skip
    """Always ends in a defined status; nothing escapes as an exception."""
    try:
        return _pipeline(data_dir=data_dir, experiment_id=experiment_id, out_dir=out_dir,
                         proposer=proposer, spec_path=spec_path, documents=documents,
                         as_of=as_of)  # fmt: skip
    except RefereeRefused as error:
        return _stop("needs_answers", f"Referee refused the input: {error}")
    except ProposerError as error:
        return _stop("error", str(error))
    except Exception as error:  # a proposer or I/O fault; the type only, never the text
        return _stop("error", f"internal error ({type(error).__name__})")
