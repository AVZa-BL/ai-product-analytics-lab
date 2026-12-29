from harness import *
from mdcheck import anomalies
ALL=("header","brief","breakdown","changelog","retention","players")
d = case_copy("base", roles=ALL)
s, e, md, js, o = run(d, roles=("header","brief","breakdown","changelog","retention","players"))
print(s, e[-2:])
print(len(md), len(js))
an = anomalies(md)
import collections
print(collections.Counter(a[0] for a in an))
print([a for a in an if a[0] not in ("heading",)][:10])
