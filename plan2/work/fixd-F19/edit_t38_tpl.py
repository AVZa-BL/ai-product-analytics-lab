import sys
path = sys.argv[1]
t = open(path, encoding="utf-8").read()

def once(old, new):
    global t
    assert t.count(old) == 1, old[:80]
    t = t.replace(old, new)

once("(the status paragraph, two bullets of the section *What is not verified*, and a new subsection under that heading)",
     "(the status paragraph, the bullet on the rates in the section *What is not verified*, and a new subsection under that heading)")
once("- What is needed: an API key in the environment of the shell (Step 2),",
     "- What is sent. Each run sends to the Anthropic API: the brief's paragraphs and the header's lines, verbatim; the text of every change-log row, verbatim; every segment name with the figures computed for it; the base names of the brief and header files; the closed schemas of the premise and the draft answers; and, on a repair round, the previous answer and the problem lines. The ledger of a draft call is at most 400,000 characters (about 70,000 for the case's files). Slice 1's proposer sets the provider's fallback option to `default`, so after a safety decline the provider may run the same request on a fallback model that it picks. The files of this task are synthetic and the repository holds no production, customer or employer data; do not use the command on files you may not send there.\n- What is needed: an API key in the environment of the shell (Step 2),")
once("The package README has the heading `## What is not verified`, and three places that say the live run has not happened or that the rates are unmeasured; the projects table of the root README says it once more. Find them (the output is what the built README prints):",
     "The package README has the heading `## What is not verified`; its status paragraph says, once, that the live run has not happened, and its bullet on the false-pass and false-reject rates says that they are unmeasured on real drafts; the projects table of the root README says the first once more. Find them (the output is what the built README prints):")
once("The output lists the heading, then the status paragraph and the first bullet under the heading, which both say that the live run has not happened, and the bullet on the false-pass and false-reject rates, which says they are unmeasured on real drafts.",
     "The output lists the heading, then the status paragraph, which says that the live run has not happened, and the bullet on the false-pass and false-reject rates, which says they are unmeasured on real drafts.")
once("No test calls a model.` (and the number of tests it quotes is what `python -m pytest -q` reports). The first bullet and the rates bullet: replace what is no longer true by what the run showed, and keep what the run did not reach.",
     "No test calls a model.` (it quotes no number of tests, and none is added). The sentence of the status paragraph on a repair sent as one more content block of the same turn says what the run showed: that a repair was made, or that none was. The rates bullet: replace what is no longer true by what the run showed, and keep what the run did not reach.")
open(path, "w", encoding="utf-8").write(t)
