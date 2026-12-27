import sys,re
fence=False
for i,l in enumerate(open(sys.argv[1]),1):
    if l.startswith("```"):
        fence = not fence
        continue
    if not fence:
        print(f"{i}: {l.rstrip()}")
