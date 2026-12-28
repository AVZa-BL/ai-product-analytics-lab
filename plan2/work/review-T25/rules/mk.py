import json
P = "cd .../work/review-T25/rules && ../../../sandbox2/analyst-iv-diagnose/.venv/bin/python "
F = []
def add(i, sev, task, claim, ev, fix, file=None):
    d = {"id": i, "severity": sev, "task": task, "claim": claim, "evidence": ev, "fix": fix}
    if file: d["file"] = file
    F.append(d)

add("R1-01", "major", "T21",
 "The words that say where the fall sits are a closed list of three forms (`accounts for`, `is concentrated in`, `offsets`). Every other way of saying it passes with no share entry read: 'mainly in', 'primarily', 'chiefly', 'the bulk of the fall is in', 'entirely/wholly in', 'limited/confined/isolated to', 'accounted for', 'holds', 'makes up', 'represents', 'contributed', 'covers'. A wrong share also passes in those forms, and `accounts for` itself reads only the share's sign, so 'ROW accounts for the fall.' passes in conclusions for a share of 37.5%. This is the headline claim of the report (where it fell), and it is not one of the classes listed in contract 8.8.",
 P + "p15.py (kind describes, cites only split.own_change_pct; fixture case, ROW share_of_change 37.5, iOS 107.5): 24 of 26 sentences print '!!FALSE-PASS', e.g. 'The fall is mainly in iOS; iOS fell 12.07%.', 'The bulk of the fall is in iOS; iOS fell 12.07%.', 'The fall is limited to iOS; iOS fell 12.07%.'. p17.py: '!!FALSE-PASS desc-ROW-mainly: The fall is mainly in ROW; ROW fell 6.11%.' and 'desc-ROW-bulk: The bulk of the fall is in ROW; ROW fell 6.11%.' (ROW holds 37.5%, the minority). p16.py: 'iOS accounted for 71.2% of the net change.' cites share_base(iOS)=71.2, kind describes -> '!!FALSE-PASS' (the share of the change is 107.5); same for 'iOS holds / makes up / represents / contributed / covers / delivers 71.2% of the net change.' (10 of the 11 sentences pass; only 'responsible for' is refused, by D14). p18.py with the where sentences of the case as context (cites split.share_of_change(ROW)): '!!FALSE-PASS c-ROW-accounts-the-fall: ROW accounts for the fall.' and 'c-ROW-mainly: The fall is mainly in ROW.'",
 "Widen the D9 share class (verify_binding `_split_words` words and the matching `verify_claims` class) with the past and progressive forms of the three words and the usual distribution words (mainly, primarily, chiefly, predominantly, bulk, lion's share, entirely, wholly, limited/confined/isolated to, holds, makes up, represents, contributed, covers); refuse them outside kind `accounts` and, inside it, read the share the way `is concentrated in` does. In kind `accounts` require the figure of the share to be written for `accounts for` too (D9 'share not stated'), so the sentence cannot say 'accounts for the fall' for a 37.5% share. Add one parametrized row to the D9 Fail table.",
 "src/analyst_iv_diagnose/verify_binding.py")

add("R1-02", "major", "T19",
 "A sentence of sections `conclusions`, `recommendations` (kind describes) needs no figure (D2 'a figure' covers only what_moved, range, where), and D1 checks only that its ids were cited earlier. So it can assert any figure-free fact in plain words that no entry holds, if it avoids the closed word lists. The report prints it as a verified conclusion.",
 P + "p14.py (fixture case; conclusions, cites only split.own_change_pct(iOS) that the body cites): all print '!!FALSE-PASS': 'The platform problem is iOS, where players are leaving.', 'iOS is where the fall is.', 'The fall happened on mobile.', 'iOS fell while the number of installs fell too.' (no installs entry exists), 'Retention dropped on iOS, so players are leaving.' (no retention entry exists). Refused for the right reason: 'Check the iOS onboarding.' and the tutorial sentence (D12 cause word), 'Android is healthy while iOS is not.' (D5 + D6).",
 "In conclusions require what the body sections require: at least one figure or date of a cited entry (or the registered figure-free forms 'X fell.' / 'X rose.' checked by D6); in recommendations the same unless kind acts. Or make a conclusion a typed restatement of a cited sentence of the body. Add a Fail row 'conclusion states a fact no cited entry holds'.",
 "src/analyst_iv_diagnose/verify_figures.py")

add("R1-03", "major", "T23",
 "Contract D15 says a `reasons` sentence has the shape '<subject> is one hypothesis for <object>' (design: 'a hypothesis has a fixed shape'). No code and no test enforces the shape (grep 'one hypothesis' in src/ finds nothing; only tests use it as a frame, tests/test_claims_b.py:353,370). Any sentence whose typed fields are right passes, including one that carries an unverified factual claim.",
 P + "p3.py (fixture case; probes d15-noshape-*; fields reasons / hypothesis / segment iOS / cause_kind acquisition / predicts segment_holds_movement / read_source acquisition_calendar; cites split.own_change_pct(iOS) + split.share_of_change(iOS)); every text below returns no Problem: 'iOS fell 12.07%.', 'Fewer new iOS players is the hypothesis for the iOS fall of -12.07%.', '... is a candidate for ...', '... might be a reason for ...', 'Fewer new iOS players is one hypothesis for the iOS fall of -12.07%, and it is the best one.', 'The iOS fall of -12.07% held 107.5% of the net change, so new players are down.', 'New iOS players are down, with the iOS fall of -12.07%.'. Only the contract-shaped sentence was expected to pass.",
 "In verify_reasons `_reason` add the shape test: `^<subject> is one hypothesis for <object>\\.$` with the subject and object non-empty and no second clause (no ',' + 'and', no 'so'); problem text starts 'D15 shape'. Add one Fail row per defect to the D15 table (wrong frame, second clause, no frame).",
 "src/analyst_iv_diagnose/verify_reasons.py")

add("R1-04", "major", "T20",
 "A quotation of the brief is exempt from the word checks only when it is verbatim (D3), but nothing refuses a quoted span in a premise sentence that is not in the brief. A paraphrase in quotation marks passes and is printed as the brief's own words; it passes with the paragraph cited and with no paragraph cited.",
 P + "p7.py (fixture noagree and case; premise section, cites paragraph 2 + movement.change_pct): 'The brief says \"players enjoy the game\"; the computed change is -7.99%.' and 'The brief says \"we think\"; the computed change is -7.99%.' print '!!FALSE-PASS' (the brief holds neither). It also passes with no paragraph cited (n-fab-quote-noparagraph).",
 "In the premise check, for each double-quoted span of at least MIN_QUOTE_CHARS refuse the sentence unless `quote_in` finds it verbatim in a cited paragraph (message 'D3 quotation is not in the cited paragraph'); add one Fail row.",
 "src/analyst_iv_diagnose/verify_binding.py")

add("R1-05", "minor", "T21",
 "D18 agree/disagree wording is a closed list (agree: is right, is correct, agrees, matches; disagree: is wrong, is incorrect, differs, overstates, understates, is off). Synonyms say the same and pass against the premise entry in both directions.",
 P + "p7.py (fixture noagree, premise size_agrees = 'no: ...'): 'The brief is accurate: its 12% is the computed -7.99%.', 'The computed -7.99% supports the brief\\'s 12%.', '... is borne out by ...', '... is in line with ...', '... is close to ...', '... reflects ...', '... equals ...' all '!!FALSE-PASS'. p6.py, fixture case (size_agrees yes): 'The brief is mistaken: ...', 'validates', 'corroborates', 'supports' pass. 'same as' is refused as equivalence and 'is consistent with' as a fit word.",
 "Add the common synonyms to both D18 lists (accurate/inaccurate, supports/contradicts, validates, corroborates, confirms, equals, in line with, close to, reflects, mistaken, borne out), or accept it as a 8.8 known pass and list the class there.",
 "src/analyst_iv_diagnose/verify_claims.py")

add("R1-06", "minor", "T19",
 "D2 checks that some cited entry holds the figure, not that the figure plays the role the words give it. Base and current swapped, a share quoted as another share, and a level compared the wrong way pass (the contract admits 'D2 alone sees only that some cited entry holds the figure', D13 row).",
 P + "p4.py, p1.py and p10.py (fixture case): '!!FALSE-PASS' for 'iOS had 4,048.1 players this week, against 3,559.7 in the base week.' (swapped), 'Daily active players were 5,234.4 in the base week and 5,688.7 in the current week.', 'Daily active players rose from 5,234.4 to 5,688.7.' (movement is a fall), 'Daily active players fell 7.99% from 5,234.4 to 5,688.7.', 'iOS had 3,559.7 players, above the 4,048.1 of the base week.', 'iOS holds 71.2% of the net change.' (cites share_base), 'iOS had a base share of 107.5%.' (cites share_of_change), '4 checks passed and 3 checks could not be run.' (n_passed=3, n_not_checkable=4). 'rose from A to B' is read by D6 only when the entry text holds the order; the swapped form with 'fell 7.99%' binds the direction to 7.99% first.",
 "Read the words next to a figure for base/current/share labels against the stat of the entry that holds it (a table label -> stat in D2), and compare two levels in a sentence numerically. Low value: accept as 8.8 known pass if the cost is high.",
 "src/analyst_iv_diagnose/verify_figures.py")

add("R1-07", "minor", "T19",
 "Fall verbs that are not on the D6 list pass against a rise (positive entry), because direction is read only from the listed words: 'shrank', 'slid', 'slipped', 'dipped', 'shed', 'sank', 'contracted', 'eased', 'slumped', 'dwindled', 'receded', 'tumbled', 'eroded', 'softened', 'weakened', 'retreated', 'diminished', 'slowed'. Against a fall the same verbs are safe (an unsigned figure after an unlisted verb is refused).",
 P + "p4.py (fixture case; Android own_change_pct +2.08; cites it): 'Android shrank 2.08%.', 'Android slid 2.08%.', 'Android slipped 2.08%.', 'Android dipped 2.08%.', ... 19 verbs, all '!!FALSE-PASS' (p4.py prints 27 false passes in all: these 19, 2 figure-free 'Android shrank/dipped; its share of the base total is 28.8%.', and the 6 swap rows of R1-06); 'Android shrank; its share of the base total is 28.8%.' also passes. Listed fall words are refused: 'Android fell 2.08%.', 'dropped', 'lost', 'decreased', 'declined' (D6 direction).",
 "Add the fall/rise synonyms to the D6 direction row (and to D2's list, see R1-11), or refuse a figure with the sign of a positive entry after any verb not on a short allowed list.",
 "src/analyst_iv_diagnose/verify_claims.py")

add("R1-08", "minor", "T21",
 "At the cut line the singling-out class (`only, sole, single, alone, no other, uniquely, unique, lone`) is a stub `_empty(\"D13\")` and 'the only' outside the D5 enumeration form is not refused, so exclusivity claims pass until T30. Known deferral, but the report and the replay at T25 present D13 as checked.",
 P + "p3.py (fixture case, cites split.own_change_pct(iOS) only; 15 false passes in all): '!!FALSE-PASS' for 'Only iOS fell 12.07%.', 'iOS alone fell 12.07%.', 'iOS is the sole platform that fell 12.07%.', 'iOS fell 12.07% and no other platform fell.', 'iOS uniquely fell 12.07%.', 'iOS is the only platform where players fell 12.07%.', 'The only platform that fell 12.07% is iOS.' (the D5 enumeration form catches only 'is the only <noun> that fell|rose' with every segment listed).",
 "None for T25 beyond noting it in the T25 handover; T30 must also refuse `the only` elsewhere (its note says so). Do not print D13 as verified until it lands (see R1-13).",
 "src/analyst_iv_diagnose/verify_claims.py")

add("R1-09", "nit", "T21",
 "Connectives and evaluation words are not on any list: 'hence', 'therefore', 'consequently', 'thus' before the fall; 'concerning', 'worrying', 'alarming', 'dramatic', 'severe', 'steep', 'notable', 'substantial', 'considerable', 'huge', 'tiny', 'modest', 'meaningful', 'serious', 'troubling', 'a lot', 'not much'. This is the design's closed-list stance, not a defect of the code; the obfuscated listed words (Cyrillic a, zero-width space, caps, bold, backticks, hyphen split, ligature, HTML entity, full-width, newline, double space, nbsp) were all refused (12 of 12).",
 P + "p9.py (fixture case, where, iOS, cites split.own_change_pct): 22 '!!FALSE-PASS', e.g. 'iOS fell 12.07%, which is concerning.', '..., which is dramatic.', '..., hence the fall.'.",
 "Optional: add the connectives (hence, therefore, consequently, thus) to the D14 causal row; leave the adjectives as a known pass (list the class in 8.8).",
 "src/analyst_iv_diagnose/verify_claims.py")

add("R1-10", "minor", "T20",
 "Two small gaps in binding: a declared crossed cell can be described by a sentence that names one of its two values, and the registered 'smallest p this check can give' (p_min) can be written as 'p = ...' with no refusal.",
 P + "p2.py (crossed), p5.py (p_min) and p1.py (year): declared `platform=iOS;country=US`, cites the crossed own_change_pct: 'iOS fell 11.54%.' -> '!!FALSE-PASS' (the figure is the cell's, the sentence says iOS). 'The change of -7.99% has p = 0.0769.' (cites range.current, range.p_min) -> '!!FALSE-PASS'. 'Daily active players fell 7.99% in 2026.' also passes (2026 comes from the ISO week text).",
 "D5 crossed: require both values of the cell to be written when the sentence names one. D8: refuse 'p =' / 'p-value' wording beside p_min (the registered phrase is 'the smallest p this check can give'). The year case is negligible.",
 "src/analyst_iv_diagnose/verify_binding.py")

add("R1-11", "minor", "T19",
 "False fail: D2's direction word list (fell, dropped, lost, down, below, rose, gained, up, above, and 'by' after them) is shorter than D6's (adds decreased, declined, lower, higher, increased, ...). A negative figure written after a D6-listed word or as 'a fall of ...' is refused 'D2 figure ... is negative: quote it with its minus sign, or right after a word that says the fall'. The message names the fix, so the repair loop can mend it, but each costs a repair round on plainly true text.",
 P + "p11.py (fixture case, cites movement.change_pct): '!!FALSE-FAIL' for 'Daily active players decreased by 7.99%.', 'declined by 7.99%', 'declined 7.99%', 'decreased 7.99%', 'showed a fall of 7.99%', 'a drop of 7.99% in daily active players', '7.99% lower than in the base week', '7.99% fewer than in the base week', 'slipped 7.99%', 'shrank by 7.99%'; and a second magnitude: 'fell by 7.99%, or 454.3 players', 'fell 454.3, or 7.99%', 'fell 7.99% (454.3 players a day)', 'lost 454.3 a day, 7.99%'.",
 "Use one direction table for D2 and D6 (the D6 row of contract 7), accept 'a fall/drop/decline/decrease of N', 'N lower/fewer', and a second magnitude after 'or' or in brackets.",
 "src/analyst_iv_diagnose/figures.py")

add("R1-12", "minor", "T20",
 "The 'K of M looks exceeded' phrase is refused without a `range` entry ('D8 range phrase form ... needs an entry of the range family of the declared series cited'), but the contract's own D19 Pass sentence ('... distinguishable from sampling noise (binomial noise only; Newcombe interval ...; 3 of 7 looks exceeded).') cites no range entry. T36 will find that row refused when it lands the D19 class.",
 P + "p5.py: '!!FALSE-FAIL 1 of 2 looks exceeded.' (cites looks.k, looks.m) -> 'D8 range phrase form ... needs an entry of the `range` family of the declared series cited'.",
 "Decide before T36: either exempt the looks phrase from the range-entry rule when the sentence cites looks.k and looks.m of the declared series, or add range.* to the D19 Pass cites in the contract.",
 "src/analyst_iv_diagnose/verify_gates.py")

add("R1-13", "minor", "T24",
 "`report._RULES = tuple(f\"D{n}\" for n in range(1, 20))` and `verification.rules` print 'D1..D19' in every diagnosis.json written at the cut line, although D10, D13 (including singling-out), D19 and most of D16 have no code until T26-T36 (D10, D19 are `_empty(...)` classes; the entries they need do not exist in the ledger at the cut line). A reader of diagnosis.json is told all 19 rules were verified.",
 "Read src/analyst_iv_diagnose/report.py:62 (`_RULES`) and report.py ~354-457 (`verification.rules`, `problems_left`, `blockers_missing`); verify_claims.WORD_CLASSES holds `_empty(\"D10\")`, `_empty(\"D13\")`, `_empty(\"D19\")`. Case ledger families at the cut line: parameters, window, check, movement, split, range, looks, premise only (148 entries).",
 "Derive `_RULES` from the rules that have code (a registry each check fills), or print only D1-D9, D11, D12, D14, D15 (typed part), D17, D18 until T36.",
 "src/analyst_iv_diagnose/report.py")

checked_ok = [
 "D1: no cite, repeated cite, id written in text but not cited (E61, e61), withheld cite (E82), 400 vs 401 character cap, conclusion citing an id the body does not cite or cited only in the premise (about 10 probes, all refused/passed as the contract says).",
 "D2 values: -7.98/-8.00 refused, -7.99 and 'fell 8%'/'5,689' pass at the stated rounding, unicode minus, full-width digits, comma decimal, '5,688.70', wrong unit (% on a level, pp on a %), spelled number, week 48, ISO week uncited or wrong, wrong date, slash and month-name dates, time 14:00, hedges (about, around, roughly, approximately, ~, more than, at least, nearly), counts and spelled quantities (Two/One/Three/twelve/dozen/both/a few), lists '5%, 10%, 20%' (about 45 probes).",
 "D2 direction: rose/up/gained/increased/grew on a fall and fell on a rise (Android) refused; D6 'from A to B' order and share direction refused.",
 "D3: brief paragraph or header line cited outside premise refused (also with a wrong figure in the quote); premise sentence with premise_state none / no brief refused (D18); premise entry cited in where refused.",
 "D5: segment/entry mismatch, two segments, two dimensions, undeclared segment, window W0 vs W1, metric mixing and metric not declared, family not allowed per section (range in where, split in what_moved), crossed cell wrong value, crossed declared as single value, enumeration incomplete or wrong sign, rank wrong (about 30). Section x kind matrix (8 sections x 5 kinds, 40 combinations) matched the contract table: zero mismatches.",
 "D9: withheld share, offsets with same sign, concentrated in ROW below base, missing share_base, accounts in kind describes, two dimensions, 'accounts for' with no share cited (about 12).",
 "D7/D8 with `partial_failed` and `gates_of`: hypothesis/product action after a failed check, rerun action must cite its check, fix_tracking/monitor not allowed after partial failure, hypothesis refused at within/edge and at n<4, n=4 passes, split_by investigate allowed at short n, read_source investigate refused at short n, monitor allowed at within (about 20).",
 "D8 range phrases: n off by one, mixed n, median off, p off (0.0770), looks missing, median uncited, wrong window, 'within' phrase on beyond_all, 'larger than' on within, 'cannot be judged: history too short' at n=12 and n=4 (refused) and at n=2 (passes), 'larger than all 2' on cannot_be_judged refused, 'unusual' passes at p_min 0.10 and is refused at 0.11, onset date on tiny refused, 'real/significant/outside usual range/beyond/exceeds/record/unprecedented/bigger' refused (about 40).",
 "D15 typed fields: no check, product check in reasons, wrong source, wrong predicts, acquisition with event, release without event, check/predicts/cause_kind on describes refused. D18: disagree word against yes, agree word against no, other metric not_computable, premise entry outside premise, wrong metric, agree beside cause entry refused.",
 "D12/D14: cause words without an event and causal wording ('following', 'on the heels', 'fueled by', 'dragged down by', 'on the back of', 'in the wake of', 'owing to', 'stemming from', 'accounts for the move', 'explains the move', 'drove the fall', 'the driver is iOS') refused; 12 obfuscations of listed words (Cyrillic, zero-width, caps, bold, backticks, hyphen split, ligature, entity, full-width, newline, double space, nbsp) refused.",
 "verify.verify tamper test shape: one edit of a passed sentence (number, segment, share word) is refused by the check that reads that part (tests/test_tamper.py read; not re-run). D17 exists as report.missing_blockers raising RuntimeError in run_diagnosis (diagnose.py:224, read, not run).",
 "About 390 sentences were probed in total (tests/rules_harness.py fixtures case, partial_failed, noagree, short, tiny and hand-registered ledger entries), above the 60 asked.",
]

not_checked = [
 "D10 (mix/rate), D13 (event frames, slots, installs, absence), D19 (retention binding), D16 beyond allowed-action and placement (seven conditions, order, free-text markers), D15 rows with an event, D11 beyond its hand-made cases: the case ledger at the cut line has no event, relation, candidates, coverage, contrast, installs, retention, lifecycle or funnel entries, so these cannot be probed until T26-T36.",
 "D1 17-cite boundary: my probe used a parameter name that does not exist (LookupError) and was not re-run.",
 "Cross-metric D5 with realistic `pp` entries (unit convention: -0.085859 quoted as -8.59 pp); my hand-made D1-retention entry used text '-2.08' with unit pp, which D2 refuses by the convention, so that result (false fail 'write no unit') is a probe artefact, not a finding.",
 "Ledger recipes ratio, weekcohorts, installs_up and rise (raise RecipeError until the entries exist); `tier` fixture digit-only segment names; `short`/`tiny` with gates recomputed for D8 allowed actions beyond the cases above.",
 "D17 end to end (only read), the CLI, replay and end-to-end tests, figure-scanner internals (slice-1 machinery), repair-loop and drop_failed behaviour: other lenses. No model, network or git call was made; no file of the project was changed (recipes.LEDGER was mutated in-process only).",
]

out = {"lens": "rules", "findings": F, "checked_ok": checked_ok, "not_checked": not_checked}
path = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T25/rules.json"
json.dump(out, open(path, "w"), indent=1, ensure_ascii=False)
print(len(F), "findings;", len(json.dumps(out)), "bytes")
