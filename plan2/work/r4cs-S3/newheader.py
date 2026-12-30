import sys, textwrap
from pathlib import Path
PATH = Path(sys.argv[1])  # the file to patch (a copy or the sandbox file)
OLD_START = "# Left out here: 53 other definitions"
OLD_END = "# New here: every other definition.\n"
NEW = (
    "Left out here: 53 other definitions (ten of them are in `tables.py` here: the escaping of a "
    "text, the word `withheld` with its reason and the lines of the sentences that are not "
    "supported; the other 43 are the readout of an A/B test, among them Referee's verdict, its "
    "effect notes, the ship wording and the counts; the texts of `What this does not tell you`; "
    "the cut of a cited line to the sentences that hold the figures of the sentence citing it: "
    "_around, _held, _passages; what is hidden of a model's text while an effect is withheld: "
    "_hidden, _prefix, _digest, NOT_AN_ID; and the lines of an empty section, the names readout.md "
    "and readout.json and the class `Readout`)."
)
lines = textwrap.wrap(NEW, width=98, break_long_words=False, break_on_hyphens=False)
block = "".join(f"# {line}\n" for line in lines)
text = PATH.read_text(encoding="utf-8")
a, b = text.index(OLD_START), text.index(OLD_END)
assert a < b and text.count(OLD_START) == 1
PATH.write_text(text[:a] + block + text[b:], encoding="utf-8")
print(block)
