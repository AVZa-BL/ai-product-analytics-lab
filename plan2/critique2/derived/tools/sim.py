import difflib,sys,re
a=open(sys.argv[1]).read().splitlines(); b=open(sys.argv[2]).read().splitlines()
sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
same=sum(x.size for x in sm.get_matching_blocks() if x.size>=3)
print(f"{sys.argv[2].split('/')[-1]}: mine {len(b)} lines, theirs {len(a)}; lines in matching runs>=3: {same} ({100*same//max(1,len(b))}% of mine)")
