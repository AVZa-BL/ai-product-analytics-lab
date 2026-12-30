# Origin: slice 1's tests/blanks.py as its plan tree wrote it (commit d9a6907; not on main): the
# block `analyst-iv/tests/blanks.py`, lines 763 to 791 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept whole.
"""The characters that draw as nothing or as a blank, written by number so that no file holds one.

`RANGES` are the default-ignorable code points of Unicode (the standard library has no such
property), `BLANK_CHARACTERS` the first character of each range and the Braille blank, which is a
symbol that is drawn as a blank. The tests of the matcher, of V2 and of the report take their
characters from here.
"""

RANGES = (
    (0x00AD, 0x00AD),  # soft hyphen
    (0x034F, 0x034F),  # combining grapheme joiner
    (0x061C, 0x061C),  # Arabic letter mark
    (0x115F, 0x1160),  # Hangul choseong and jungseong fillers
    (0x17B4, 0x17B5),  # Khmer inherent vowels
    (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
    (0x200B, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
    (0x202A, 0x202E),  # embeddings and overrides of the text direction
    (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
    (0x3164, 0x3164),  # Hangul filler
    (0xFE00, 0xFE0F),  # variation selectors
    (0xFEFF, 0xFEFF),  # zero-width no-break space
    (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
    (0xFFF0, 0xFFF8),  # unassigned
    (0x1BCA0, 0x1BCA3),  # shorthand format controls
    (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
    (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
)
BRAILLE_BLANK = "\N{BRAILLE PATTERN BLANK}"
BLANK_CHARACTERS = (*(chr(low) for low, _ in RANGES), BRAILLE_BLANK)
