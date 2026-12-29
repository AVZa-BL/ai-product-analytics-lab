import sqlite3, collections, sys
con = sqlite3.connect('cov2.data')
ctx = dict(con.execute("select id, context from context"))
files = dict(con.execute("select id, path from file"))
print(len(ctx), 'contexts', len(files),'files')
tables = [r[0] for r in con.execute("select name from sqlite_master where type='table'")]
print(tables)
# arcs
arc_ctx = collections.defaultdict(set)   # (file, from, to) -> set(ctx ids)
for f, c, a, b in con.execute("select file_id, context_id, fromno, tono from arc"):
    arc_ctx[(f,a,b)].add(c)
print(len(arc_ctx), 'arcs')
import pickle
pickle.dump((ctx, files, dict(arc_ctx)), open('arcs.pkl','wb'))
