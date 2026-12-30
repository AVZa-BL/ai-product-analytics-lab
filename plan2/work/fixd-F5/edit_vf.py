"""The F5 edit of verify_figures.py, applied to the text of the file given as argv 1. Every replacement
is exact, and it applies to the T30 quote (the sandbox's text) and to the T19 quote alike: the earlier
quote gets this change and nothing of the later one."""
import re
import sys
import textwrap

path = sys.argv[1]
s = open(path).read()
LATER = "Two phrases of the frames" in s  # the T30 text


def sub(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)


# ---- header: the new names
if LATER:
    sub(
        "_periods, _FRAME_FIGURES, _in_the_frames.\n",
        "_periods, _FRAME_FIGURES, _in_the_frames,\n# _FALLS, _AROUND, _markup.\n",
    )
else:
    sub(
        "# _without_event_name, _names, _without_quotations, _periods.\n",
        "# _without_event_name, _names, _without_quotations, _periods, _FALLS, _AROUND, _markup.\n",
    )

# ---- docstring
sub(
    "written in the text of a cited entry; a date or an instant that no cited entry holds is refused in\n"
    "the same way (`figures.scan_dates`).\n",
    "written in the text of a cited entry; a date (ISO, or written with dots, 30.11.2026) or an instant\n"
    "that no cited entry holds is refused in the same way (`figures.scan_dates`).\n",
)


def keep_spans(text):
    """Join the spaces of each `code span` with a mark so that a wrap never splits it."""
    return re.sub(r"`[^`]*`", lambda m: m.group().replace(" ", "\x00"), text)


def rewrap_paragraph(first_words, old_fragment, new_fragment):
    """Change one sentence of a paragraph of the docstring and wrap the paragraph again."""
    global s
    start = s.index(first_words)
    end = s.index("\n\n", start)
    text = " ".join(s[start:end].split("\n"))
    assert text.count(old_fragment) == 1, (text.count(old_fragment), old_fragment)
    text = keep_spans(text.replace(old_fragment, new_fragment))
    wrapped = textwrap.fill(text, width=100, break_long_words=False, break_on_hyphens=False)
    s = s[:start] + wrapped.replace("\x00", " ") + s[end:]


rewrap_paragraph(
    "An unsigned figure right after a direction word",
    "`below` and `above` read the figure before them as well.",
    "`below`, `above`, `up` and `down` read the figure before them as well (`7.99% down`), but a "
    "`down` or an `up` that `to` or `by` follows belongs to the figure after it "
    "(`from 5,688.7 down to 5,234.4`).",
)

sub(
    "the premise`, `hedge`); the rules of the rows assert it. The `closed` sets are part of the\n"
    "signature of every check; the names come from the cited entries' locations.\n",
    "the premise`, `hedge`); the rules of the rows assert it. A figure that fits a cited entry only with\n"
    "the other sign is told which of three it is: the sign, a word that D2 does not read (`declined`),\n"
    "or Markdown round the figure (emphasis, a code span), which stands between the figure and its\n"
    "word. The `closed` sets are part of the signature of every check; the names come from the cited\n"
    "entries' locations.\n",
)

# ---- the words that read a figure after it, and the words of the advice
sub(
    '_WORDS = "|".join(_DIRECTION)\n'
    '_BEFORE = re.compile(rf"(?<!\\w)({_WORDS})$", re.IGNORECASE)  # ends the text before a figure\n'
    '_AFTER = re.compile(r"\\s*(below|above)(?!\\w)", re.IGNORECASE)  # `5 pp below`: after a figure\n',
    '_WORDS = "|".join(_DIRECTION)\n'
    '_FALLS = ", ".join(word for word, sign in _DIRECTION.items() if sign < 0)  # for the advice\n'
    '_BEFORE = re.compile(rf"(?<!\\w)({_WORDS})$", re.IGNORECASE)  # ends the text before a figure\n'
    "# `5 pp below`, `7.99% down`: after a figure. A down or an up that `to` or `by` follows belongs to\n"
    "# the figure after it (`from 5,688.7 down to 5,234.4`, `5,234.4 down by 7.99%`).\n"
    '_AFTER = re.compile(r"\\s*(below|above|(?:up|down)(?!\\s+(?:to|by)\\b))(?!\\w)", re.IGNORECASE)\n'
    "# The Markdown that stands between a figure and the word before it: the same mark right before and\n"
    "# right after it (the underscores of emphasis are spaces by the time a figure is read).\n"
    '_AROUND = {"*": "Markdown emphasis", "`": "a code span"}\n',
)

# ---- _word_for: the docstring
sub(
    '    """The direction word that reads a figure: the one right before it, after `by` and a hedge, or,\n'
    '    for below and above, the one right after it (`5 pp below`)."""\n',
    '    """The direction word that reads a figure: the one right before it, after `by` and a hedge, or,\n'
    '    for below, above, up and down, the one right after it (`5 pp below`, `7.99% down`)."""\n',
)

# ---- _markup, between _word_for and _near_miss
sub(
    "        return found.group(1).lower()\n    return None\n\n\n"
    "def _near_miss(figure: Figure, sources: list[Source]) -> str | None:\n",
    "        return found.group(1).lower()\n    return None\n\n\n"
    "def _markup(plain: str, figure: Figure) -> str | None:\n"
    '    """The Markdown that a figure stands in, or None: the same mark right before and right after it\n'
    '    (`**7.99%**`, `7.99%` in back ticks)."""\n'
    "    before, after = plain[: figure.start], plain[figure.end : figure.end + 1]\n"
    "    return _AROUND.get(after) if before[-1:] == after else None\n\n\n"
    "def _near_miss(figure: Figure, sources: list[Source], markup: str | None) -> str | None:\n",
)
sub(
    "    whatever the word counts, so it is not told to write pp: the word may be a count.\"\"\"\n",
    "    whatever the word counts, so it is not told to write pp: the word may be a count. A fall written\n"
    "    without its sign is told its cause: Markdown comes between the figure and its word, or the\n"
    '    figure needs its minus sign or one of the words that are read."""\n',
)
sub(
    "            if other.value < 0:\n"
    "                return (\n"
    '                    f"{entry_id} is negative: quote it with its minus sign, or right after a "\n'
    '                    "word that says the fall (fell, dropped, lost, down, below)"\n'
    "                )\n",
    "            if other.value < 0:\n"
    "                if markup is not None:\n"
    "                    return (\n"
    '                        f"{entry_id} is negative, and the figure stands in {markup}, which comes "\n'
    '                        "between it and the word that says a fall: write the figure as plain text "\n'
    '                        f"next to one of {_FALLS}"\n'
    "                    )\n"
    "                return (\n"
    '                    f"{entry_id} is negative: quote it with its minus sign, or next to one of the "\n'
    '                    f"words that say a fall ({_FALLS}; no other word is read)"\n'
    "                )\n",
)

# ---- refused, judge, wrong_figures
sub(
    "    def refused(figure: Figure, sources: list[Source], level: bool = False) -> str:\n",
    "    def refused(figure: Figure, sources: list[Source], level: bool, markup: str | None) -> str:\n",
)
sub(
    "        if (fit := _near_miss(figure, sources)) is not None:\n",
    "        if (fit := _near_miss(figure, sources, markup)) is not None:\n",
)
sub(
    "    def judge(\n        figure: Figure, word: str | None, sources: list[Source], level: bool\n    ) -> tuple[Refusal | None, bool]:\n",
    "    def judge(\n"
    "        figure: Figure, word: str | None, sources: list[Source], level: bool, markup: str | None\n"
    "    ) -> tuple[Refusal | None, bool]:\n",
)
sub(
    '            return ("D2", partial(refused, figure, sources, level)), False\n',
    '            return ("D2", partial(refused, figure, sources, level, markup)), False\n',
)
sub(
    "            refusal, holds = judge(figure, word, sources, level)\n",
    "            refusal, holds = judge(figure, word, sources, level, _markup(plain, figure))\n",
)
open(path, "w").write(s)
print("edited", path, "(later text)" if LATER else "(earlier text)")
