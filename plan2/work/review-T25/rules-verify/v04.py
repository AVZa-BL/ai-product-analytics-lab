from vlib import *
P2="paragraph 2"
kw=dict(section="premise", segment="all", event=None)
cites=[P2, mv("change_pct")]
print("== premise sentences with quoted spans")
for t in ['The brief says "fell 8% week over week"; the computed change is -7.99%.',          # verbatim
          'The brief says "players enjoy the game"; the computed change is -7.99%.',          # not in brief
          'The brief says "we think"; the computed change is -7.99%.',
          'The brief says "the tutorial caused it"; the computed change is -7.99%.',          # verbatim cause quote
          'The brief says "the new tutorial broke it"; the computed change is -7.99%.',       # paraphrase, cause word
          'The brief says "the release is real"; the computed change is -7.99%.']:            # noise word inside fabricated quote
    show("quote", t, cites, **kw)
print("== no paragraph cited")
show("quote-noparagraph", 'The brief says "players enjoy the game"; the computed change is -7.99%.', [mv("change_pct")], **kw)
print("== the same words without quotation marks")
show("noquote", 'The brief says players enjoy the game; the computed change is -7.99%.', cites, **kw)
