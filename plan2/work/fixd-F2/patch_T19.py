import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F2/tools")
import secpatch as sp
from pathlib import Path

S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sections/"
T19 = S + "T19.md"
text = Path(T19).read_text(encoding="utf-8")
_, _, body = sp.block_span(text, "tests/test_figures.py")
assert body == sp.orig_text("tests/test_figures.py"), "T19 block is not the file as it was"
sp.swap_to_sandbox(T19, "tests/test_figures.py")
sp.replace_text(T19, "The two files hold 35 tests and 657 rows", "The two files hold 35 tests and 656 rows")
sp.replace_text(T19, "17 tests of 471 rows for the number matcher", "17 tests of 470 rows for the number matcher")
sp.replace_text(T19, "and 29 rows are new (471 in all)", "and 28 rows are new (470 in all)")
sp.replace_text(T19,
    "| `test_a_character_reference_is_written_out_however_many_digits_it_has` (5 rows) | `unescaped` writes out `&amp;`, `&quot;`, decimal and hexadecimal references, a reference of 5,000 digits (a reference to no character, written U+FFFD) and zeros in front of a small number.",
    "| `test_a_character_reference_is_written_out_however_many_digits_it_has` (4 rows) | `unescaped` writes out `&amp;`, `&quot;`, decimal and hexadecimal references, a decimal reference of 5,000 digits (a reference to no character, written U+FFFD) with or without its semicolon and zeros in front of a small number.")
