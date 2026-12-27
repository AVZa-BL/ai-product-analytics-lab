"""Review fixes to T03 (idempotent, with backups): the order of the statistics of `split`, and two Parameters notes.

1. `FAMILIES["split"].stats` (locations.py) and the typed TABLE of tests/test_locations.py: `share_base`, `share_current`
   and `rank` stand after `rate_term_pp`, so that the additive list and the ratio list of the committed contract (3.4) can
   each be read off in its own order (the ids of the entries of a ratio split follow it). The additive order is unchanged.
2. parameters.py: the note of `gross_floor` says what the 10% is of; the note of `p_min_act` says `(so n is at least 9)`.

The sandbox files, the quoted blocks of sections/T03.md and the prose of T03.md and T03.tpl.md (which carries `@@FILE@@`
placeholders in place of the blocks) are edited together. Every replacement must apply exactly once (or, when the
text is already new, zero times and the new text exactly once).
"""

import shutil
import sys
from pathlib import Path

P2 = Path(__file__).resolve().parent.parent
SB = P2 / "sandbox" / "analyst-iv-diagnose"
BACKUP = P2 / "work" / "patches" / "review-t08-batch1"
LOC = SB / "src/analyst_iv_diagnose/locations.py"
PAR = SB / "src/analyst_iv_diagnose/parameters.py"
TLOC = SB / "tests/test_locations.py"
MD = P2 / "sections/T03.md"
TPL = P2 / "sections/T03.tpl.md"

LOC_EDITS = [
    (
        '            "share_of_change": _P1,\n            "share_base": _P1,\n            "share_current": _P1,\n'
        '            "rank": _N,\n            "residual": _V,\n',
        '            "share_of_change": _P1,\n            "residual": _V,\n',
    ),
    (
        '            "rate_term_pp": _PP,\n            "rate_effect_pp": _PP,\n',
        '            "rate_term_pp": _PP,\n            "share_base": _P1,\n            "share_current": _P1,\n'
        '            "rank": _N,\n            "rate_effect_pp": _PP,\n',
    ),
    (
        '        optional=("age",),\n        stats={\n            "base": _V,\n            "current": _V,\n            "change": _V,\n'
        '            "own_change_pct": _P2,\n',
        '        optional=("age",),\n        # one order from which each list of the contract for this family can be read off in its own\n'
        '        # order: `share_base`, `share_current` and `rank` close the additive list and the ratio list\n'
        '        stats={\n            "base": _V,\n            "current": _V,\n            "change": _V,\n'
        '            "own_change_pct": _P2,\n',
    ),
]
TEST_EDITS = [
    (
        '        "share_of_change=pct1 share_base=pct1 share_current=pct1 rank=cnt residual=val cuts=cnt "\n'
        '        "shares_withheld=words numerator_base=cnt/val numerator_current=cnt/val "\n'
        '        "denominator_base=cnt/val denominator_current=cnt/val denominator_change=cnt/val "\n'
        '        "denominator_change_pct=pct2 rate_base=pct2 rate_current=pct2 rate_change_pp=pp "\n'
        '        "rate_term_pp=pp rate_effect_pp=pp mix_effect_pp=pp reversal=words entry_exit=words "\n'
        '        "numerator_effect_pp=pp denominator_effect_pp=pp",\n',
        '        "share_of_change=pct1 residual=val cuts=cnt "\n'
        '        "shares_withheld=words numerator_base=cnt/val numerator_current=cnt/val "\n'
        '        "denominator_base=cnt/val denominator_current=cnt/val denominator_change=cnt/val "\n'
        '        "denominator_change_pct=pct2 rate_base=pct2 rate_current=pct2 rate_change_pp=pp "\n'
        '        "rate_term_pp=pp share_base=pct1 share_current=pct1 rank=cnt "\n'
        '        "rate_effect_pp=pp mix_effect_pp=pp reversal=words entry_exit=words "\n'
        '        "numerator_effect_pp=pp denominator_effect_pp=pp",\n',
    ),
]
PAR_EDITS = [
    (
        '        note="what acts must have at least the history that a word needs",\n',
        '        note="what acts must have at least the history that a word needs (so n is at least 9)",\n',
    ),
    (
        '        note="the shares of a whole dimension are withheld when the net change is small",\n',
        '        note=(\n'
        '            "10% of the sum of the absolute segment changes: the shares of a whole dimension are "\n'
        '            "withheld when the net change is small against the gross movements"\n'
        '        ),\n',
    ),
]
PROSE_OLD = (
    "and, after `FAMILIES`, the code: four functions and the small helpers they share. `make` and `parse` end in the same check"
)
PROSE_NEW = (
    "and, after `FAMILIES`, the code: four functions and the small helpers they share. The statistics of a family stand "
    "in one order from which each of the contract's lists for that family can be read off in its own order: the additive "
    "list and the ratio list of `split` both end in `share_base`, `share_current` and `rank`, so these three stand after "
    "the names that only the ratio list holds, and the entries of a ratio split are numbered as the contract's list gives "
    "them. `make` and `parse` end in the same check"
)


def apply(text: str, edits: list[tuple[str, str]], where: str) -> str:
    for old, new in edits:
        if text.count(old) == 1:
            text = text.replace(old, new)
        elif text.count(old) == 0 and text.count(new) == 1:
            continue  # applied before
        else:
            raise SystemExit(f"{where}: the text to change is found {text.count(old)} time(s):\n{old}")
    return text


def main() -> None:
    BACKUP.mkdir(parents=True, exist_ok=True)
    for path in (LOC, PAR, TLOC, MD, TPL):
        target = BACKUP / path.name
        if not target.exists():
            shutil.copyfile(path, target)
    new_loc = apply(LOC.read_text(encoding="utf-8"), LOC_EDITS, "locations.py")
    new_par = apply(PAR.read_text(encoding="utf-8"), PAR_EDITS, "parameters.py")
    new_test = apply(TLOC.read_text(encoding="utf-8"), TEST_EDITS, "test_locations.py")
    md = MD.read_text(encoding="utf-8")
    md = apply(md, LOC_EDITS + TEST_EDITS + PAR_EDITS, "T03.md blocks")
    md = apply(md, [(PROSE_OLD, PROSE_NEW)], "T03.md prose")
    tpl = apply(TPL.read_text(encoding="utf-8"), [(PROSE_OLD, PROSE_NEW)], "T03.tpl.md prose")
    for path, text in ((LOC, new_loc), (TLOC, new_test), (PAR, new_par), (MD, md), (TPL, tpl)):
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)
    print("T03: locations.py, parameters.py, test_locations.py, T03.md and T03.tpl.md patched")


if __name__ == "__main__":
    sys.exit(main())
