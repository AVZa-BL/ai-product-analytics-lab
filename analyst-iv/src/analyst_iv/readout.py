"""The pipeline: documents, mapping, Referee, ledger, draft, verify, report."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from analyst_iv.documents import Document
from analyst_iv.draft import draft_report
from analyst_iv.ledger import Ledger
from analyst_iv.mapping import map_spec
from analyst_iv.proposers import Proposer, ProposerError
from analyst_iv.referee_bridge import (
    RefereeFailed,
    RefereeRefused,
    ledger_from_report,
    run_referee,
)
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


OUTPUTS = ("readout.md", "readout.json")


def _publish(out: Path, texts: tuple[str, str]) -> None:
    """Both files or neither: write temp files, then move them into place."""
    temps = [out / f".{name}.tmp" for name in OUTPUTS]
    try:
        for temp, text in zip(temps, texts, strict=True):
            temp.write_text(text, encoding="utf-8")
        for temp, name in zip(temps, OUTPUTS, strict=True):
            os.replace(temp, out / name)
    except BaseException:
        for path in (*temps, *(out / name for name in OUTPUTS)):
            path.unlink(missing_ok=True)
        raise


def _pipeline(*, data_dir: str | Path, experiment_id: str, out_dir: str | Path,
              proposer: Proposer, spec_path: str | Path | None,
              documents: tuple[Document, ...], as_of: str | None) -> ReadoutResult:  # fmt: skip
    out = Path(out_dir)
    for name in OUTPUTS:  # a failed run must never leave the last run's readout behind
        (out / name).unlink(missing_ok=True)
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
    _publish(out, (render_markdown(report), json.dumps(report, indent=2)))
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
        return _stop("needs_answers", "Referee refused the input", error.lines)
    except RefereeFailed as error:
        return _stop("error", str(error))
    except ProposerError as error:
        return _stop("error", str(error))
    except Exception as error:  # a proposer or I/O fault; the type only, never the text
        return _stop("error", f"internal error ({type(error).__name__})")
