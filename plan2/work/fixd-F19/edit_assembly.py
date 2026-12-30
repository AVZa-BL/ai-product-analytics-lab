import re
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/assembly/"


def patch(path, pairs):
    t = open(P + path, encoding="utf-8").read()
    for old, new in pairs:
        assert t.count(old) == 1, (path, old[:70])
        t = t.replace(old, new)
    open(P + path, "w", encoding="utf-8").write(t)


# the glossary: the word class row and the fence row
patch("templates/front-glossary.md", [
    ("A list is a list: a paraphrase that uses no listed word passes, which is why a person reads the model-written sections. |",
     "A list is a list: a paraphrase that uses no listed word passes, and so do inflected and hedged forms of a listed word that the list does not write out (*culprits*, *effects of*, *owes to*, *it was due in part to*), which is why a person reads the model-written sections. |"),
    ("The *data fence* of a prompt holds untrusted text (the brief, the words of a file) bound to its own digest, so that the model sees it only inside that block. |",
     "The *data fence* of a prompt holds untrusted text (the brief, the words of a file) bound to its own digest: untrusted text in message content reaches a prompt only inside a fenced block, while segment and metric names also appear as enum values in the output schema, where the checks, not the fence, bind them. |"),
])

# the owner box: the word lists never met a model
patch("parts_front.py", [
    ('''        "sentence that a person would keep is unmeasured, and a paraphrase that uses no listed word passes.",''',
     '''        "sentence that a person would keep is unmeasured. A paraphrase that uses no listed word passes, and so do inflected and "
        "hedged forms of a listed word (*culprits*, *effects of*, *owes to*, *it was due in part to*: 28 of 28 tried); whether to "
        f"close them is a question for you ({parts_close.question_mark(ctx, 'q_closed_lists')}).",'''),
])

# the not-verified bullet on the word lists
patch("templates/close-not-verified.md", [
    ("a figure-free claim in plain words that no entry holds, and a premise quotation that need not be verbatim. Later tasks closed some of them",
     "a figure-free claim in plain words that no entry holds, and a premise quotation that need not be verbatim. The critique of the whole plan added inflected and hedged forms of a listed causal word (*culprits*, *effects of*, *owes to*, *it was due in part to*), which a list that is not written out form by form does not refuse. Later tasks closed some of them"),
    ("- **The README states counts that no test reads.** Its counts, flags, exit codes and descriptions of the report were written from the code and the tests as read once; the checks of T37 read only the imported names, the methods and some places of the root README, so a later change can leave a stale statement that nothing refuses. Compared with the tree when this plan was assembled, {{readme_compare}}. *What would check it:* read the README against a fresh run after any change. *Source:* T37.",
     "- **The README states figures and behaviour that no test reads.** Its flags, exit codes, header keys, limits, descriptions of the report and account of what a live run sends were written from the code as read once; the checks of T37 read only the imported names, the methods and some places of the root README, so a later change can leave a stale statement that nothing refuses. It prints no count of tests, rule rows or forms. *What would check it:* read the README against a fresh run after any change. *Source:* T37."),
])

# Q6: the class of inflected and hedged forms, a third option, and the recommendation
patch("templates/close-questions.md", [
    ("Summary: The word lists are closed by design; the reviews found classes of wording that pass them.",
     "Summary: The word lists are closed by design; the reviews found classes of wording that pass them, among them inflected and hedged forms of listed causal words."),
    ("and a hyphen or hidden character inside `mix effect`. Each passes because the list is closed.",
     "and a hyphen or hidden character inside `mix effect`. One class is different in kind, because the contract says that every form of a list is written out (its causal and closed-world rows are lemma tables): inflected forms of a listed causal word that the built list does not write out (`culprits`, `effects of`, `impacts of`, `owes to`, `linked with`, `ties to`, `involves`, `driver`, `causal`, `causation`), and a hedge or other filler word inside a listed phrase, because a phrase is matched only as adjacent words (`it was due in part to`, `due partly to`, `thanks in part to`, `contributed in part to`, `stems in part from`). Of 28 such sentences tried, all 28 passed all six checks, where the 14 listed forms they stand for were all refused. Each passes because the list is closed."),
    ("- Widen the lists now :: Each word or class is a row of the forms data and a rule edit;",
     "- Keep the other lists closed, write out the inflections of the listed causal words and let the multiword causal phrases take up to two filler words :: Each inflection is a row of the forms data and an edit of the list, and the filler rule is an edit of how a phrase is matched; it refuses the sentences of the class above and also refuses an honest sentence that puts a filler word inside a phrase (`due, as the log shows, to`), at a rate that is unmeasured until the live run.\n- Widen the lists now :: Each word or class is a row of the forms data and a rule edit;"),
    ("Recommended: Keep the lists closed and add the known classes to the contract's list of known passes (as built) :: The false-reject rate of the lists is unmeasured, and a refused sentence costs a repair round; widen only the words that the live run shows a model writing.\nBasis: planner\nBuilt: recommended\nMeanwhile: The plan builds the lists as the contract gives them; the live run measures what they refuse.",
     "Recommended: Keep the other lists closed, write out the inflections of the listed causal words and let the multiword causal phrases take up to two filler words :: The inflections are the forms that the contract's own rule asks for, so they are a gap of the lists against their definition and not a new class of words, and a causal word is the one class whose false pass is a claim about why; widen the other classes only with the words that the live run shows a model writing, since the false-reject rate is unmeasured and a refused sentence costs a repair round.\nBasis: planner\nBuilt: Keep the lists closed and add the known classes to the contract's list of known passes (as built)\nMeanwhile: The plan builds the lists as they stand, so the inflected and hedged forms above pass until you decide; the live run measures what the lists refuse."),
    ("Source: build notes, known passes found by the review of T18 to T25; build contract amendments on that review and on the fix run for T33 to T37 (item g).",
     "Source: build notes, known passes found by the review of T18 to T25; build contract amendments on that review and on the fix run for T33 to T37 (item g); the critique of the whole plan (inflected and hedged forms)."),
])

# the build part that compared the README's counts with the tree: the README prints none
t = open(P + "parts_close.py", encoding="utf-8").read()
m = re.search(r"def _readme_compare\(c: common\.Ctx\) -> common\.Num:.*?\n\n\n(?=def _batteries)", t, re.S)
assert m
t = t[:m.start()] + t[m.end():]
old = '"word_classes": _word_classes, "readme_compare": _readme_compare, "battery_rows": _batteries,'
assert t.count(old) == 1
t = t.replace(old, '"word_classes": _word_classes, "battery_rows": _batteries,')
old = '"t37": ("No contract change: the README states the measured counts, and three shell checks guard what it lists.", ["T37"]),'
assert t.count(old) == 1
t = t.replace(old, '"t37": ("No contract change: the README prints no count of tests, rule rows or forms, and three shell checks guard what it lists.", ["T37"]),')
open(P + "parts_close.py", "w", encoding="utf-8").write(t)
print("ok")
