import json

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F5/"
fg = {m["name"]: m for m in json.load(open(P + "mutants3.json"))}
vf = {m["name"]: m for m in json.load(open(P + "mutants2.json"))}
T19 = [
    ("figures.py: a day of 32 or more is read as a date (the day bound 3[01] widened to 3[0-2])", "fg-day-31"),
    ("figures.py: a month of 13 is read as a date (the month bound 1[0-2] widened to 1[0-3])", "fg-month-12"),
    ("figures.py: a day of 0 is read as a date", "fg-day-0"),
    ("figures.py: a month of 0 is read as a date", "fg-month-0"),
    ("figures.py: a date written with dots may have a year of two digits (01.01.25 is read as a date)", "fg-two-digit-year"),
    ("figures.py: a dotted date may follow a letter or a dot (v1.12.2026 and 10.0.12.2026 are read as dates)", "fg-no-left-edge"),
    ("figures.py: a dotted date may be followed by a dot or a digit (1.12.2026.1 and 1.12.20265 are read as dates)", "fg-no-right-edge"),
    ("figures.py: the day and the month of a date written with dots are swapped", "fg-day-month-swapped"),
    ("figures.py: a date written with dots that does not exist (31.02.2026) is left out of the dates and not kept as its text", "fg-missing-date-dropped"),
    ("figures.py: the ISO dates are listed before the dates written with dots, not in the order of the text", "fg-text-order-lost"),
    ("figures.py: scan_dates reads no date written with dots", "fg-dotted-not-read"),
]
T30 = [
    ("verify_figures.py: `up` and `down` are no longer read after a figure (only `below` and `above`)", "vf-after-no-up-down"),
    ("verify_figures.py: `up` is no longer read after a figure (`down` is)", "vf-after-no-up"),
    ("verify_figures.py: `down` is no longer read after a figure (`up` is)", "vf-after-no-down"),
    ("verify_figures.py: a `down` or an `up` that `to` follows is read as the direction of the figure before it", "vf-after-to-not-excluded"),
    ("verify_figures.py: a `down` or an `up` that `by` follows is read as the direction of the figure before it", "vf-after-by-not-excluded"),
    ("verify_figures.py: a `down` or an `up` that `to` or `by` follows is read as the direction of the figure before it, both", "vf-after-nothing-excluded"),
    ("verify_figures.py: a word that starts with `down` after a figure (`downloaded`) is read as `down`", "vf-after-word-edge"),
    ("verify_figures.py: the advice for a missing minus sign lists the words that say a rise, not a fall", "vf-falls-lists-rises"),
    ("verify_figures.py: any mark after a figure, not only the same mark on both sides, is told as Markdown round it", "vf-markup-any-mark"),
    ("verify_figures.py: a code span round a figure is not told as the cause", "vf-markup-code-span-not-read"),
    ("verify_figures.py: emphasis marks round a figure are not told as the cause", "vf-markup-emphasis-not-read"),
    ("verify_figures.py: the advice for a figure in Markdown is left out (the sign is told instead)", "vf-near-miss-no-markup-branch"),
    ("verify_figures.py: every fall written without its sign is told that its figure stands in Markdown", "vf-markup-always-told"),
    ("verify_figures.py: the Markdown that a figure stands in is not handed to the judgement of the figure", "vf-markup-not-passed"),
]


def rec(entries, src):
    out = []
    for text, key in entries:
        caught_by = src[key]["caught_by"]
        assert caught_by, key
        out.append({"change": text, "caught_by": caught_by, "caught": True})
    return out


r19, r30 = rec(T19, fg), rec(T30, vf)
for r in r19 + r30:
    print(r["change"][:90], "<-", r["caught_by"][-70:])
json.dump({"T19": r19, "T30": r30}, open(P + "new_records.json", "w"), indent=1)
