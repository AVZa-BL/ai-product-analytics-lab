"""Hand-made changes of the T35 code: apply one, run the tests, restore. Writes mutations.json."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
ROOT = P / "sandbox2" / "analyst-iv-diagnose"
SRC = ROOT / "src" / "analyst_iv_diagnose"
OUT = P / "work" / "T35" / "mutations.json"
ENV = {**os.environ, "PYTEST_ADDOPTS": "-p no:cacheprovider", "RUFF_NO_CACHE": "true"}
MINE = ["tests/test_gate_states_retention.py", "tests/test_gate_seeds_retention.py"]
RULES = ["tests/test_rules.py", "-k", "contrast or reasons:14"]

H, G, D = "hypotheses.py", "gates.py", "diagnose.py"
MUTATIONS = [
    (H, 'elif sign < 0:\n        state = "does_not_fit"', 'elif sign < 0 and excludes:\n        state = "does_not_fit"',
     "the interval decides before the point estimate: an opposite sign with an interval that contains zero is not does_not_fit"),
    (H, "excludes = Fraction(low.text) > 0 or", "excludes = Fraction(low.text) >= 0 or",
     "an interval whose low end is exactly 0 excludes zero"),
    (H, "or Fraction(high.text) < 0", "or Fraction(high.text) <= 0",
     "an interval whose high end is exactly 0 excludes zero"),
    (H, "if sign > 0 and excludes and settled:", "if sign > 0 and excludes:",
     "a provisional cell is read like an observable one"),
    (H, "if sign > 0 and excludes and settled:", "if sign < 0 and excludes and settled:",
     "the same-sign state is given to the opposite sign"),
    (H, 'return f"{Decimal(text) * 100:+.2f}"', 'return f"{Decimal(text) * 100:.2f}"',
     "a change in points is printed without its sign"),
    (H, "timedelta(days=days - 1)", "timedelta(days=days)",
     "the last cohort day of the contrast is one day late"),
    (H, "return TOO_FEW_DAYS if scope in rows else NOT_A_COLUMN", "return TOO_FEW_DAYS",
     "a scope the table has no column of is told as too few comparable days"),
    (H, "    if not rows:\n        return RETENTION_NOT_READ\n", "    if False:\n        return RETENTION_NOT_READ\n",
     "a run with no retention table is told as too few comparable days"),
    (H, "if abs(size) < SHARE_FLOOR * abs(Fraction(net.text)):", "if abs(size) <= SHARE_FLOOR * abs(Fraction(net.text)):",
     "the share floor of the rate term is exclusive"),
    (H, 'state="same sign, size not read" if size * Fraction(net.text) > 0 else "does_not_fit"',
     'state="same sign, size not read" if size * Fraction(net.text) < 0 else "does_not_fit"',
     "the sign of the rate term against the net change is turned round"),
    (H, "if abs(percent) < MOVE_FLOOR * 100:", "if abs(percent) <= MOVE_FLOOR * 100:",
     "the move floor of the installs is exclusive"),
    (H, "    if net is not None and change is not None:\n        return _read_installs(",
     '    if net is not None and change is not None and scope != "all":\n        return _read_installs(',
     "the lifecycle is read before the installs of the whole"),
    (H, 'side = "below" if percent < 0 else "above"', 'side = "below"',
     "a rise of the installs is worded as days below the base week"),
    (H, 'brief = _DAYS_OF_INSTALLS.sub(r", first \\1 the base week on ", read.detail)', "brief = read.detail",
     "the final text gives the gate line's wording of the installs"),
    (H, 'if stat == "change_pp":\n        return _read_rate_term', 'if stat != "change_pp":\n        return _read_rate_term',
     "a retention headline is read from the rate change and a count headline from the rate term"),
    (H, 'settled=state.text == "observable"', "settled=True",
     "the cell of a segment is read as settled whatever its state"),
    (H, 'and parse(entry.location).keys["ev"] == event', "and True",
     "an event reads the contrast of any event"),
    (H, 'keys.get("age") == age:\n            found[keys["stat"]] = entry', 'keys.get("age") == age or True:\n            found[keys["stat"]] = entry',
     "the split of a segment is read at any age"),
    (G, 'rival.ev == "acquisition" and rival.fit.unread == hypotheses.NEW_PLAYERS_NOT_READ',
     'rival.ev == "acquisition" and rival.fit.state == "cannot_say"',
     "a rival read as under the move floor raises the new-players blocker"),
    (G, 'if _headline_kind(ledger, header) != "additive":\n        return []', "if False:\n        return []",
     "a retention headline gets a contrast blocker for each event"),
    (G, "if event.id not in held", "if True",
     "an event that has its contrast gets the contrast blocker"),
    (G, "== hypotheses.TOO_FEW_DAYS", "!= hypotheses.RETENTION_NOT_READ",
     "an event whose scope the table has no column of gets the contrast blocker"),
    (G, 'fill = {"contrast_min_days": str(CONTRAST_MIN_DAYS)}', 'fill = {"contrast_min_days": str(CONTRAST_MIN_DAYS + 1)}',
     "the blocker names a wrong number of days"),
    (G, "hypotheses.pauses(event) or any(fit.state == \"fits\" for fit in own)", "hypotheses.pauses(event)",
     "a campaign whose own new-players fit fits is offered a product test"),
    (G, 'age = str(spec.ages[0]) if header.headline == "retention"', 'age = str(spec.ages[-1]) if header.headline == "retention"',
     "the range of a retention headline is read at the last declared age"),
    (G, 'and keys["seg"] == "all" and keys.get("age") == age:', 'and keys["seg"] == "all":',
     "the range is read from the entries of any age"),
    (D, "m.age == spec.ages[0]", "m.age == spec.ages[-1]",
     "the premise reads the change of the last declared age"),
]


def run(args: list[str]) -> tuple[bool, str]:
    done = subprocess.run(
        [".venv/bin/python", "-m", "pytest", "-q", "--tb=no", "-x", "-rf", *args],
        cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=900,
    )
    failed = re.findall(r"^FAILED (\S+)", done.stdout, re.M)
    return done.returncode != 0, failed[0] if failed else ""


def main() -> None:
    results = json.loads(OUT.read_text()) if OUT.exists() else []
    seen = {row["change"] for row in results}
    for file, old, new, change in MUTATIONS:
        if change in seen:
            continue
        path = SRC / file
        text = path.read_text()
        if text.count(old) != 1:
            sys.exit(f"{change}: {text.count(old)} places for {old!r}")
        path.write_text(text.replace(old, new))
        try:
            caught, by = run(MINE)
            stage = "mine"
            if not caught:
                caught, by = run(RULES)
                stage = "rules"
            if not caught:
                caught, by = run([])
                stage = "suite"
        finally:
            path.write_text(text)
        results.append({"change": change, "caught_by": by.split("::", 1)[-1] if caught else "no test", "caught": caught, "stage": stage})
        OUT.write_text(json.dumps(results, indent=2) + "\n")
        print(("caught " if caught else "SURVIVED ") + change, "<-", by, flush=True)


main()
