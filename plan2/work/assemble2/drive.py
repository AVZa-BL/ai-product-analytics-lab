import sys, os
P2 = os.environ["P2"]
sys.path.insert(0, P2 + "/assembly")
sys.dont_write_bytecode = True
import common, parts_close as pc
what = sys.argv[1]
ctx = common.make_ctx()
stem = {"q": "90-owner-questions", "m": "61-mutation-table", "e": "60-evidence", "r": "62-review", "d": "70-decisions",
        "f": "72-refinements", "n": "80-not-verified", "t": "80-not-verified-tasks"}[what]
if stem == "90-owner-questions":
    items = pc.question_items(ctx)
text = pc.PARTS[stem](ctx)
print(len(text.split("\n")), "lines")
probs = common.part_problems(stem, text)
print("\n".join(probs) or "no problems")
open(f"{P2}/work/assemble2/out_{stem}.md", "w").write(text)
