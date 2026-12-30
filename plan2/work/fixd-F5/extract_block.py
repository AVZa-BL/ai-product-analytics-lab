import re, sys
sec, rel = sys.argv[1], sys.argv[2]
text = open(sec).read()
m = re.search(r'<!-- file: analyst-iv-diagnose/' + re.escape(rel) + r' -->\n(`{3,})[a-z]*\n(.*?)\n\1\n', text, re.S)
sys.stdout.write(m.group(2) + '\n')
