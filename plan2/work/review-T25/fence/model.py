"""Helpers to write model answers for the case: the clean replay with cites turned into ids."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

PROJECT = Path(
    "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763"
    "/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
)
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(PROJECT))
sys.dont_write_bytecode = True

from common import copy_case  # noqa: E402

from analyst_iv.proposers import ReplayProposer  # noqa: E402
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare  # noqa: E402
from analyst_iv_diagnose.draft import closed_sets  # noqa: E402
from analyst_iv_diagnose.premise import run_premise  # noqa: E402

CLEAN = json.loads((PROJECT / "tests" / "replays" / "clean.json").read_text())


def id_of(ledger, location: str) -> str:
    found = [e.id for e in ledger if e.location == location]
    assert len(found) == 1, (location, found)
    return found[0]


class Case:
    def __init__(self, name: str, brief: bool = True) -> None:
        d = copy_case(name)
        self.dir = d
        self.paths = {"header": d / "header.md", "breakdown": d / "breakdown.csv"}
        if brief:
            self.paths["brief"] = d / "brief.md"
        self.request = DiagnoseRequest(
            paths=self.paths, current=None, base=None, no_model=False, max_repairs=2
        )
        quotes = None
        if brief:
            proposer = ReplayProposer({"mapping": CLEAN["mapping"]})
            quotes, _ = run_premise(
                prepare(self.request).inputs.ledger,
                proposer,
                metric="Daily active players",
                max_repairs=2,
            )
        self.prepared = prepare(self.request, quotes)
        self.ledger = self.prepared.ledger
        self.gates = self.prepared.gates
        self.closed = closed_sets(
            self.ledger, self.prepared.header, self.gates, has_brief=brief
        )

    def sentence(self, index: int = 3) -> dict:
        """One sentence of the clean replay (index 3 is the what_moved one), cites as ids."""
        s = copy.deepcopy(CLEAN["draft"][0]["sentences"][index])
        s["cites"] = [id_of(self.ledger, c) for c in s["cites"]]
        return s

    def answer(self, *sentences: dict) -> str:
        return json.dumps({"sentences": list(sentences)})

    def clean_draft(self) -> dict:
        out = []
        for s in CLEAN["draft"][0]["sentences"]:
            s = copy.deepcopy(s)
            s["cites"] = [id_of(self.ledger, c) for c in s["cites"]]
            out.append(s)
        return {"sentences": out}
