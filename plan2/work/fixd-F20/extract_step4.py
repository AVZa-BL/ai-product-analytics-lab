"""Print the python body of the Step 4 heredoc of the T38 section (argv[1])."""
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
m = re.search(r"python - [^\n]*<<'EOF'\n(.*?)\nEOF\n", text, re.S)
assert m, "no step 4 script"
print(m.group(1))
