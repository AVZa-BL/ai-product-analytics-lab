"""Dump the ledger texts, the gate lines and the events table of the case's file sets, and of the
two probe scenarios, so that a before and an after can be compared. usage: dump.py OUTFILE
Run with the sandbox venv python from the project folder."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from analyst_iv_diagnose import tables
from analyst_iv_diagnose.diagnose import prepare
from tests.case_data import edited, file_set
from tests.test_log_pipeline import QUOTES, ask


def dump(prepared) -> dict:
    gates = prepared.gates
    return {
        "ledger": [[e.location, e.text, bool(e.withheld)] for e in prepared.ledger],
        "events_table": tables.events_table(prepared.ledger),
        "gates": {
            g.ev: [g.state, tables.gate_line(gates, g.ev, final=False)] for g in gates.events
        }
        if gates is not None
        else {},
        "blockers": [[b.code, b.where, b.text] for b in gates.blockers] if gates else [],
    }


out = {}
for name in ("A", "B", "C", "day_pair"):
    files = file_set(name)
    request = ask(files)
    if name == "day_pair":
        from tests.case_data import DAY_PAIR_FLAGS

        request = ask(files, current=DAY_PAIR_FLAGS["current"], base=DAY_PAIR_FLAGS["base"])
    out[name] = dump(prepare(request, QUOTES))
# the case with a typo scope and an unknown dimension (the second is the existing path)
for tag, row in {
    "typo": "2026-11-19,,release,platform=ios,,iOS 3.4: new tutorial",
    "nocell": "2026-11-19,,release,platform=Windows,,iOS 3.4: new tutorial",
    "nocolumn": "2026-11-19,,release,region=EU,,iOS 3.4: new tutorial",
}.items():
    folder = Path(tempfile.mkdtemp(prefix="g1-"))
    files = edited(
        file_set("A"), "changelog", lambda text, row=row: f"{text.rstrip()}\n{row}\n", folder
    )
    out[tag] = dump(prepare(ask(files), QUOTES))
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, sort_keys=True))
print("wrote", sys.argv[1], {k: len(v["ledger"]) for k, v in out.items()})
