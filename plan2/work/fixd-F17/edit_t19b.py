import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F17")
from rep import rep
BOTH = [
 ("Each was read against the code of this task and 35 are carried as written, so that none of the code that the rows guard is left to the tests of the earlier state: a range",
  "Each was read against the code of this task and 35 are carried as written, each because a change of `figures.py` passed every test of the first state and fails the row: a range"),
 ("are made to `verify_figures.py` as T30 leaves it and are counted under T30.\n\n", "are made to `verify_figures.py` as T30 leaves it and are counted under T30.\n\n"),
]
NEWP = ("were made to `verify_figures.py` as T30 leaves it and are counted under T30.\n\n"
        "The 35 changes made for the rows that slice 1's plan added later are to `figures.py`: each of the 17 ranges of blank characters widened by one code point at its low or its high end (27 of the 34 change something, and each is refused by the row of the character it adds) and the decimals of a quotient written with an exponent, a reference of zeros and one of seven digits beside a long one, a number with an exponent and a size, the decimals of a figure in points, a hyphen-minus, a letter between digits and the longest cell (8). Each is refused by one row alone, and the 477 rows of the first state pass all 35.\n\n")
P2 = [BOTH[0], ("were made to `verify_figures.py` as T30 leaves it and are counted under T30.\n\n", NEWP)]
rep("T19.tpl.md", P2)
rep("T19.md", P2)
