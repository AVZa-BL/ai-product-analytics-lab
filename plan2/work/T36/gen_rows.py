"""Builds tests/data/rules/retention_words.json, the contrast.json additions and the forms file
of T36 from the contract's example export plus hand-made rows. Not committed."""

import json
import sys
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PROJECT = P / "sandbox2" / "analyst-iv-diagnose"
KEYS = (
    "id ok why section kind text cites metric windows segment event age cause_kind predicts check "
    "action expect fixture others prior"
).split()
EX = {r["cell"]: r for r in json.load(open(P / "ground/oracle-reuse/data/examples.json"))}
D1 = "D1 retention of installs"


def row(cell: int, **change) -> dict:
    r = {k: EX[cell][k] for k in KEYS}
    r.update(change)
    return r


def base(cell: int, **change) -> dict:
    """A hand-made row built on an export row."""
    return row(cell, **change)


def only(cites: list[str], *stats: str) -> list[str]:
    return [c for c in cites if any(f'stat="{s}"' in c for s in stats)]


def without(cites: list[str], *stats: str) -> list[str]:
    return [c for c in cites if not any(f'stat="{s}"' in c for s in stats)]


# the export rows that need no change ------------------------------------------------------------
plain = [39, 40, 43, 44, 45, 46, 47, 48, 52, 54, 55, 58, 59, 69, 70, 74, 75, 76, 85, 104, 105,
         117, 118, 143]
rows = {c: row(c) for c in plain}
# the why of a row is the start of the line the code writes
rows[49] = row(49, why="D6 quantifier ('both')")
rows[106] = row(106, why="D14 verdict word ('rules out')")
# the contract's US range entry does not exist (a segment has one only where a log scope names it),
# so the sentence cites the total's entries, which is what a model can cite
rows[51] = row(
    51, cites=[c.replace('seg="country=US"', 'seg="all"') for c in EX[51]["cites"]]
)
rows[50] = row(50)

ordered = [rows[c] for c in sorted(rows)]

# hand-made rows, from the contract text ---------------------------------------------------------
c43 = EX[43]
no_dimension = base(
    43,
    ok=False,
    why="D10 dimension",
    text="The marginal change of -2.08 pp in D1 retention of installs is a mix effect of -2.99 pp "
    "and a rate effect of +0.91 pp.",
)
no_marginal = base(
    43,
    ok=False,
    why="D10 marginal",
    text="By platform, the change of -2.08 pp in D1 retention of installs is a mix effect of "
    "-2.99 pp and a rate effect of +0.91 pp.",
)
one_effect = base(
    43,
    ok=False,
    why="D10 both effects",
    text="By platform, the marginal mix effect in D1 retention of installs is -2.99 pp.",
    cites=without(c43["cites"], "rate_effect_pp", "change_pp"),
)
definition = next(c for c in EX[48]["cites"] if 'stat="definition"' in c)
audience_no_shares = base(
    44, ok=False, why="D10 shares", text="The audience shifted toward Android.", cites=[definition]
)
reversal = EX[47]["cites"]
term_ios = next(c for c in reversal if "rate_term_pp" in c and "platform=iOS" in c)
reversal_one_term = base(
    47,
    ok=False,
    why="D10 reversal form",
    cites=[c for c in reversal if c != term_ios],
)
reversal_wrong_way = base(
    47,
    ok=False,
    why="D10 reversal form",
    text=EX[47]["text"].replace("although the rate rose in both", "although the rate fell in both"),
)
distinguishable = EX[118]["text"]
no_binomial = base(
    118,
    ok=False,
    why="D19 distinguishable from sampling noise",
    text=distinguishable.replace("binomial noise only; ", ""),
)
no_interval = base(
    118,
    ok=False,
    why="D19 distinguishable from sampling noise",
    text="The change of -2.08 pp in D1 retention of installs is distinguishable from sampling "
    "noise (binomial noise only; 3 of 7 looks exceeded).",
    cites=without(EX[118]["cites"], "newcombe_low", "newcombe_high", "interval_level"),
)
contrast = EX[67]
for_a_contrast = base(
    67,
    ok=False,
    why="D19 distinguishable from sampling noise",
    text="iOS 3.4 has iOS installs retaining 45.57% at D1 from 2026-11-19 against 42.65% in the 7 "
    "days before, which is distinguishable from sampling noise (binomial noise only; 3 of 7 looks "
    "exceeded).",
    cites=EX[67]["cites"]
    + only(EX[118]["cites"], "newcombe_low", "newcombe_high", "interval_level")
    + [c for c in EX[118]["cites"] if c.startswith("looks")],
)
# the interval entries of the total belong to the total, the contrast's series is iOS: the cite of
# the interval entries is of seg all, which the D5 rule takes for a total's entry
looks_without_cites = base(
    118,
    ok=False,
    why="D8 range phrase form",
    text="The change of -2.08 pp in D1 retention of installs is not clear: 3 of 7 looks exceeded.",
    cites=[c for c in EX[118]["cites"] if "change_pp" in c or "definition" in c],
)
daily_where_it_is_read = base(
    52,
    ok=False,
    why="D13 installs clause",
    text=EX[52]["text"].replace(
        "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 "
        "days, first on 2026-11-23",
        "the daily installs of the scope were not read",
    ),
    cites=without(EX[52]["cites"], "days_below_base", "first_day_below_base", "length_days"),
)
hyp_cohort = base(
    143,
    text="A change in cohort quality is one hypothesis for the change of -2.08 pp in D1 retention "
    "of installs.",
)
hyp_everyone = base(
    143,
    text="That the release hit everyone is one hypothesis for the change of -2.08 pp in D1 "
    "retention of installs.",
)

# the battery -------------------------------------------------------------------------------------
free = json.load(open(PROJECT / "tests/data/rules/contrast.json"))[4]  # the D16 free-text Pass
tail = free["text"].split("; ", 1)[1]
battery = [
    {
        **free,
        "id": "A1",
        "text": "Revert iOS 3.4 for iOS players, the point where the iOS fall starts; " + tail,
        "battery": "A1",
    },
    {
        **free,
        "id": "FT2",
        "ok": False,
        "why": "D16 free text",
        "text": "Pull iOS 3.4 from iOS players, whose new tutorial players hit on first launch and "
        "leave; " + tail,
        "battery": "FT2",
    },
    {
        **{k: EX[48][k] for k in KEYS},
        "id": "C14",
        "ok": True,
        "why": "",
        "text": "The D1 retention of installs speaks against the brief's mechanism, with a change "
        "of -2.08 pp.",
        "cites": only(EX[48]["cites"], "change_pp", "definition"),
        "battery": "C14",
    },
]

hand_made = [
    no_dimension, no_marginal, one_effect, audience_no_shares, reversal_one_term,
    reversal_wrong_way, no_binomial, no_interval, for_a_contrast, looks_without_cites,
    daily_where_it_is_read, hyp_cohort, hyp_everyone,
]
for r, name in zip(hand_made, (
    "D10-dimension", "D10-marginal", "D10-effects", "D10-shares", "D10-reversal-terms",
    "D10-reversal-direction", "D19w-binomial", "D19w-interval", "D19w-contrast", "D8-looks",
    "D13-clause", "D19-hypothesis", "D19-hypothesis",
), strict=True):
    r["id"] = name
everything = ordered + hand_made + battery
out = PROJECT / "tests/data/rules/retention_words.json"
out.write_text(json.dumps(everything, indent=2) + "\n")
print(len(everything), "rows in retention_words.json")

# contrast.json additions -------------------------------------------------------------------------
path = PROJECT / "tests/data/rules/contrast.json"
have = json.loads(path.read_text())
if not any(r["id"] == "D13-contrast" for r in have):
    adds = [
        row(67),
        row(68),
        row(131),
        row(169),
        row(175, why="D16 condition 7"),
        row(181, why="D16 condition 4"),
    ]
    path.write_text(json.dumps(have + adds, indent=2) + "\n")
    print("contrast.json:", len(have), "->", len(have) + len(adds))
