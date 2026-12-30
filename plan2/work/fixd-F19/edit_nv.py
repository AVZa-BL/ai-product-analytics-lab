import sys
path = sys.argv[1]
t = open(path, encoding="utf-8").read()

def once(old, new):
    global t
    assert t.count(old) == 1, old
    t = t.replace(old, new)

once("""- **The live run has not happened.** Slice 1's `AnthropicProposer` has not been run, and a repair
  sent as one more content block of the same turn has not been tried with a model. This package
  inherits that untried behaviour.
""", "")
once("""  bindings and the listed words only. The word lists and the frames are lists. The false-pass and
  false-reject rates of the 17 word classes are unmeasured on real drafts. False rejects are
""", """  bindings and the listed words only. The word lists and the frames are lists, and a list is not
  closed under inflection: a paraphrase that uses no listed word passes, and so do some inflected
  and hedged forms of a listed word (`culprits`, `effects of`, `owes to`, `it was due in part to`).
  The false-pass and false-reject rates of the 17 word classes are unmeasured on real drafts. False
  rejects are
""")
once("""- **No real data has been used**: every export is synthetic, and the shapes of real exports (lag,
  definitions, crossed dimensions), and real retention exports above all, are unknown. The reader
  contracts are proposals.""", """- **No real data has been used**: every export is synthetic and the repository holds no
  production, customer or employer data. The shapes of real exports (lag, definitions, crossed
  dimensions), and real retention exports above all, are unknown. The reader contracts are
  proposals.""")
open(path, "w", encoding="utf-8").write(t)
