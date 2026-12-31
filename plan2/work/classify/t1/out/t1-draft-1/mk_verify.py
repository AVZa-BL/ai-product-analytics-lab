import json
T = "tests/test_gap_t1_draft_1.py::"
FROZEN = T + "test_what_was_parsed_and_checked_cannot_be_changed_in_place[%s]"
P = "analyst_iv_diagnose/draft.py:%s:bool:True->False"
frozen_reason = (
    "Re-ran the first agent file twice on the original (8 passed each time, ruff clean), then applied the mutant: only the %s param fails "
    "('DID NOT RAISE FrozenInstanceError'). No src code assigns to these records or hashes them (AST scan: no attribute store outside self; probe over 222 "
    "tests of draft, verify, report: 0 hash calls), so this is a judgement call that I keep as a minor gap: the repo pins the same property for Fact and Diagnosis "
    "('cannot change between the check of its text and the write'), and Diagnosis is frozen only shallowly, so the frozen records it holds are what make that hold deeply. "
    "The design and contract do not fix it."
)
frozen_evidence = (
    "mutant applied, tests/test_gap_t1_draft_1.py: 1 failed (%s), 7 passed; original: 8 passed twice; "
    "ver_probe.py: hash=0 over 222 tests, ver_diff.py: mutant makes hash ok->TypeError path only for direct hash() and setattr ok."
)
kw_reason = (
    "Confirmed equivalent. kw_only=True->False only lets a positional %s(...) call through and fills __match_args__: ver_diff.py shows repr, ==, replace, asdict, hash and "
    "FrozenInstanceError identical to the original, and only the positional call differs. AST scan of src and tests: no positional construction of any of the six classes, no match statement, "
    "no inspect or fields() use; probe over 222 tests saw 0 positional constructions (the one star-star site is Expect(**given), keyword only). The repo never pins kw_only for any dataclass."
)
kw_evidence = (
    "ver_scan.py: POSITIONAL=0, MATCH=0; ver_probe.py: 0 positional init events for Sentence, Expect, DraftReport, Dropped, ClosedSets; "
    "ver_diff.py: only positional 'TypeError'->'ok' differs; new tests pass on the mutant and the whole suite passed on it (first agent). "
    "Unverified: external code that builds these types positionally (none in the repository)."
)
rows = []
for line, name in [(123, "SectionRule"), (179, "Expect"), (191, "Sentence"), (220, "DraftReport"), (235, "Dropped"), (243, "ClosedSets")]:
    rows.append(dict(id=P % f"{line}:18", final_verdict="gap", changed=False, severity="minor",
                     test=FROZEN % name, reason=frozen_reason % name, evidence=frozen_evidence % name))
    rows.append(dict(id=P % f"{line}:32", final_verdict="equivalent", changed=False, severity="none",
                     test="", reason=kw_reason % name, evidence=kw_evidence))
rows.sort(key=lambda r: (int(r["id"].split(":")[1]), int(r["id"].split(":")[2])))
rows += [
    dict(id="analyst_iv_diagnose/draft.py:415:7:cond:if-True", final_verdict="gap", changed=False, severity="result",
         test=T + "test_an_answer_without_the_expect_key_is_listed_as_a_violation_and_is_no_crash",
         reason="Confirmed. A model answer that leaves out the key `expect` makes the original list \"S1: missing key 'expect'\" (from the missing-key line above) and raise AnswerError for the repair loop; "
                "the mutant evaluates item[\"expect\"] and raises KeyError, which repair.py does not catch (it catches only AnswerError), so cli.py:247 reports a bug instead of a repair round. "
                "No existing test drops `expect` itself (test_draft.py drops `action` and `expect.relation` only). The test is minimal; it could equally be one more row of MALFORMED.",
         evidence="original: 8 passed twice; mutant: FAILED with KeyError: 'expect' at draft.py:416 inside pytest.raises(AnswerError)."),
    dict(id="analyst_iv_diagnose/draft.py:614:27:elem:delete-0", final_verdict="gap", changed=False, severity="format",
         test=T + "test_the_statement_block_is_a_heading_the_gate_lines_and_a_blank_line_before_the_ask",
         reason="Confirmed gap, not unpinned text: the heading is part of the block sent to the model and neither the contract nor the design mentions it (grep of docs). "
                "The existing test only checks that the gate lines occur somewhere in the block and that it ends with the ask. The new test fails on the mutant with an assertion that the block starts with heading, gate lines and a blank line.",
         evidence="mutant applied: FAILED, AssertionError: block.startswith('What this diagnosis may say\\n<gate lines>\\n\\n') is False (block starts with 'window shape: passed'); original: passed twice."),
    dict(id="analyst_iv_diagnose/draft.py:614:77:elem:delete-2", final_verdict="gap", changed=False, severity="format",
         test=T + "test_the_statement_block_is_a_heading_the_gate_lines_and_a_blank_line_before_the_ask",
         reason="Confirmed gap: the blank line between the gate lines and the ask is model-prompt layout, not fixed by contract or design, and nothing pinned it. "
                "The same test as for 614:27 kills it (one test, two mutants, one behaviour: the layout of the statement block). It fails on the mutant with a startswith assertion, not a test error.",
         evidence="mutant applied: FAILED, AssertionError: startswith(heading + gate lines + '\\n\\n') is False; the ask follows 'events offered: none' after a single newline; original: passed twice."),
]
ids = json.load(open("../../batches.json"))
want = [b for b in ids if b["name"] == "t1-draft-1"][0]["ids"]
assert sorted(r["id"] for r in rows) == sorted(want), (len(rows), len(want))
rows.sort(key=lambda r: want.index(r["id"]))
out = dict(batch="t1-draft-1", test_file="", results=rows,
           notes="No new test needed: the first agent file /tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/classify/t1/out/t1-draft-1/test_gap_t1_draft_1.py stands unchanged and every gap node id points into it (8 tests, passed twice on the original, each of the 9 gap mutants fails exactly its node). "
                 "All verdicts of the first agent are confirmed. The six frozen=True mutants are a judgement call: strictly no input reaches them, kept as minor gaps because the repo pins immutability of Fact and Diagnosis; if that rule is read strictly they become equivalent and the parametrized test can be dropped. "
                 "The six kw_only mutants are equivalent (repo pins kw_only nowhere).")
json.dump(out, open("verify.json", "w"), indent=1)
print(len(rows))
