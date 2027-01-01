"""Differential experiment for the equivalence claims (73, 113:51, 113:76, 115) of verify_gates.py.

build: run the real pipeline on the data fixtures (and ledger recipes that the gates read) and
       pickle (ledger, gates) per fixture.
run:   load the pickles and run check_gates on a grid of hand-typed sentences; print one hash per
       fixture and the number of problems.
The fixtures named IMPOSSIBLE-* are states that no run gives; they show that the grid can tell the
mutants from the original.
"""

from __future__ import annotations

import dataclasses
import hashlib
import itertools
import pickle
import sys
from pathlib import Path

OUT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/classify/t12/out/t12-verify-gates-1/diff_fixtures.pkl")
REAL = ["case", "partial_failed", "noretention", "tier", "daypair", "retention6w",
        "campaign_logged", "short", "tiny", "within", "lean", "ratio"]


def build() -> None:
    from analyst_iv_diagnose.gates import compute_gates, gate_facts
    from tests import recipes
    from tests.rules_harness import fixture

    data = {}
    for name in REAL:
        f = fixture(name)
        data[name] = (f.ledger, f.gates)
    base = fixture("case")
    for name, puts in {
        "IMPOSSIBLE-n4-p0.04": (recipes._range("n", "4", 4.0), recipes._range("p_min", "0.0400", 0.04)),
        "IMPOSSIBLE-late-failed": (recipes._check("late_arriving_data", "state", "failed: r; checkable with: i"),),
        "IMPOSSIBLE-late-failed-n19": (
            recipes._check("late_arriving_data", "state", "failed: r; checkable with: i"),
            recipes._range("n", "19", 19.0), recipes._range("p_min", "0.0500", 0.05),
        ),
    }.items():
        ledger = recipes.apply(base.ledger, recipes.LedgerRecipe(put=puts), windows=base.windows)
        gates = compute_gates(ledger, header=base.header, events=base.events, has_brief=True)
        data[name] = (ledger, gates)
    OUT.write_bytes(pickle.dumps(data))
    print("built", list(data))


def run() -> None:
    from analyst_iv_diagnose.draft import DraftReport
    from analyst_iv_diagnose.verify_gates import check_gates
    from tests.test_verify_gates import HYPOTHESIS, PRODUCT_ACTION, sentence

    data = pickle.loads(OUT.read_bytes())
    actions = [None, "provide_data", "rerun_when_complete", "fix_tracking", "monitor",
               "investigate", "run_check", "product_action"]
    kinds = [("describes", "recommendations"), ("hypothesis", "reasons"), ("coincides", "coincides"),
             ("acts", "recommendations")]
    texts = ["x", "this is one of 3 listed events"]
    cause = [None, "instrumentation", "release_content"]
    total = hashlib.sha256()
    for name, (ledger, gates) in data.items():
        checks = [loc.location for loc in ledger if loc.location.startswith("check|")]
        ranges = [e.location for e in ledger if e.location.startswith("range|")][:3]
        own = [e.location for e in ledger if e.location.startswith("split|")][:1]
        cite_sets = [[]] + [[c] for c in checks] + [[r] for r in ranges] + [own] + [checks[:3], checks]
        digest = hashlib.sha256()
        count = problems = 0
        for (kind, section), action, text, ck, cites in itertools.product(
            kinds, actions, texts, cause, cite_sets
        ):
            fields = {"kind": kind, "section": section, "action": action, "cause_kind": ck}
            s = sentence(text, cites, ledger, **fields)
            out = check_gates(DraftReport(sentences=(s,)), ledger, gates)
            digest.update(repr([(p.code, p.where, p.message) for p in out]).encode())
            count += 1
            problems += len(out)
        total.update(digest.digest())
        print(f"{name:32s} sentences={count} problems={problems} hash={digest.hexdigest()[:12]}")
    print("TOTAL(real only)", end=" ")
    h = hashlib.sha256()
    for name, (ledger, gates) in data.items():
        pass
    print(total.hexdigest()[:12])


if __name__ == "__main__":
    sys.path.insert(0, str(Path.cwd()))
    build() if sys.argv[1] == "build" else run()
