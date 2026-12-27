import json, collections
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/"
S = json.load(open("slots.B.json"))
R = json.load(open(P + "oracle-reuse/data/examples.B.json"))
NOTES = json.load(open("notes.B.json"))
by_cell = {r["cell"]: r for r in R}
sec = collections.OrderedDict()
for s in S:
    k = s["row"].split(" ")[0]
    d = sec.setdefault(k, collections.Counter())
    d["slots"] += 1; d[s["kind"]] += 1; d["P" if s["tag"].startswith("P") else "F"] += 1
rowsets = collections.defaultdict(set)
for s in S: rowsets[s["row"].split(" ")[0]].add(s["row"])
reccount = collections.defaultdict(collections.Counter)
for r in R:
    k = r["row"].split(" ")[0]
    reccount[k]["rec"] += 1; reccount[k]["P" if r["ok"] else "F"] += 1; reccount[k]["rep"] += r["repeat_of"] is not None
out = []
w = out.append
w("# ex-B: the example sentences of contract section 8, read by reader B (revision 8)\n")
w("Source: `base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md` (626 lines). Output: `ground/oracle-reuse/data/examples.B.json` (179 records, 26 keys each). Check: `ground/ex-B.check.py` (run, prints OK). Everything below is read from the contract (\"line N\") or run (script output).\n")
w("## 1. Method\n")
w("- **Tables.** `work-ex-B/cells.py` splits every table row of section 8 on `|` outside backticks. Pass/Fail rows are the rows of 8.1 to 8.6 whose last two cells are the Pass and the Fail column (8.3 and 8.4 have five columns Class, Words, Rule, Pass, Fail; the claim-kinds table of 8.3, the battery 8.7 and the known passes 8.8 have no Pass/Fail columns and are not exported). Result: 2 + 12 + 15 + 17 + 4 + 8 = **58 rows** (as line 30), 116 physical Pass/Fail table cells, no row with a wrong column count.")
w("- **Example slots.** A Pass or Fail table cell holds one or more examples separated by `<br>`. Each is a **slot**; all 183 slots are numbered 1..183 in document order (`cell` in the JSON). The contract's own word \"cells\" (line 30: 169 cells) means these printed slots, not table cells (116): see section 3.")
w("- **Own slot** (126): a quoted sentence (a printed one) followed by a bracket and, for a Fail, ` - why` (the contract's em dash). The bracket is read with parenthesis-depth matching, split at top level on `,`, and checked: section (one of 7.2), kind, `W0`, segment, event, `cause/predicts/check`, action, fixture, `after ...`, `cites ...` (the cite list in backticks, or a group name EVC, F4C, PA, INST of line 9). `validate_own` in `build_B.py` fails the build if a bracket token is not typed into a field or a cite is missing from `cites`. A bracket of the form `as in the Pass but X` is built from the base record with the printed text and cites (section 4, second table).")
w("- **Derived slot** (42): no printed sentence, a rule: `Pass 1 but X`, `the Pass with \"a\" replaced by \"b\"`, `Pass 1 without ...`, `(as in Pass 1 but X)`. The record is the base record copied; X is applied to the typed fields; the text is edited by the stated replacement or removal (asserted to occur exactly once). Section 4 lists each with its rule.")
w("- **Pointer slot** (11, `kind` pointer): `as D5`, `as D13`, `the last Fail of D13 (1 and 2 swapped)`, `as D2, counts`, `as D4`, `as D9`, `as D10`, `as D8 (a split_by investigation)`, `as D16, order` (x2) and the second `as D5`. Each gets **one** record that copies the first referenced example (the Fail pointer copies the last Fail of D13); `repeat_of` holds the slot number copied. The contract does not say how many sentences a pointer to a whole row stands for; one representative is the smallest reading (open issue 9).")
w("- **No record**: the 2 `see the rows` slots of the D2 row (cells 6, 7: the D2 row holds no example of its own) and the 2 D17 report-text slots (cells 132, 133: a renderer test on a report text, not a sentence; line 30 counts one report text). 183 - 4 = **179 records**.")
w("- **Fields.** `cell` = slot number; `line` = contract line of the table row; `row` = section and the row label as printed (`8.3 D5, crossed cells`); `id` = a row-level code, one per row (`D1`, `D1c` = the `D1 (conclusions)` row, `D2-direction`, ..., `D16-support`; the mapping is `ROWID` in `work-ex-B/build_B.py` and is 1:1 with `row`); `repeat_of` = the slot of the cell this one repeats (textual repeat or pointer), else null; `battery` false; `notation_cites` = the cite list exactly as the cell prints it (group names such as EVC, F4C, PA, INST unexpanded; for a derived slot the rule text).")
w("- **cites** are the notation of line 9 with groups expanded to explicit entries: `family.stat(segment, event)` in parentheses when the family has them (`split.own_change_pct(iOS)`, `relation.lag_start(iOS, ev5)`), `[D1]` suffix as printed, `brief paragraph 2` as printed. Segment values stay as printed (`iOS`, `iOS;US`), the typed `segment` field uses the closed-set spelling (`platform=iOS`, `platform=iOS;country=US`). No cite carries a window mark except one (open issue 6).")
w("- **Typed fields not printed.** `metric` and `age`: `age` is \"1\" iff a `[D1]` cite is present; `metric` is the retention metric when a `[D1]` cite or a retention/contrast entry is cited, the players' metric for a `lifecycle` entry, `none` when only `installs` (and `window`) entries are cited (7.1, line 321), else the header's metric (the first anchor Fail \"D1 cites nothing\" keeps it, so a sentence without a metric-bearing cite takes it too). `segment` not printed = `all` when a cited family has a segment key (movement, split, range, relation, retention, installs, candidates, lifecycle, contrast), else `none`. `event` only from the bracket. `windows` `W1`, `W0` only when the bracket says so. `others` null except the D1 (conclusions) records (the cite of the Pass). `prior` from `after ACQ/CAMP/REL` as 4-element lists `[action, cause_kind, check, segment]`. `expect` for typed `run_check` sentences (section 5, issue 11).")
w("- **Anchors.** The first four records equal the four records of `sandbox/analyst-iv-diagnose/tests/data/rules/evidence.json` (D1 Pass; D1 Fail \"D1 cites nothing\"; D1 Fail \"D1 text over the cap\", the Pass text eight times, 439 characters; D1c Pass with `others` = the Pass cite) in every field except the cites, which are in the contract's notation (`movement.change_pct`) instead of full locations; the comparison script converted the anchor locations to the notation and found all 20 anchor fields and the cites equal.\n")
w("## 2. Counts per section (measured)\n")
w("| Section | Rows | Printed slots | Own | Derived | Pointer | No record | Pass slots | Fail slots | Records | Records Pass | Records Fail | `repeat_of` set |")
w("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
tot = collections.Counter()
for k, d in sec.items():
    rc = reccount[k]
    norec = d["see"] + d["report"]
    w("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d |" % (k, len(rowsets[k]), d["slots"], d["own"], d["derived"], d["pointer"], norec, d["P"], d["F"], rc["rec"], rc["P"], rc["F"], rc["rep"]))
    for a, b in (("rows", len(rowsets[k])), ("slots", d["slots"]), ("own", d["own"]), ("derived", d["derived"]), ("pointer", d["pointer"]), ("norec", norec), ("P", d["P"]), ("F", d["F"]), ("rec", rc["rec"]), ("RP", rc["P"]), ("RF", rc["F"]), ("rep", rc["rep"])):
        tot[a] += b
w("| **all** | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d |\n" % tuple(tot[a] for a in ("rows", "slots", "own", "derived", "pointer", "norec", "P", "F", "rec", "RP", "RF", "rep")))
w("`repeat_of` set on 16 records: 11 pointer slots and 5 textual repeats (cells 83, 84, 134, 138, 141; section 3). Rows with a record: 56 (the D2 row and the D17 row hold none).\n")
w("## 3. Comparison with line 30\n")
w("Line 30: \"165 sentences run, in 58 rows of section 8; the tables print 169 cells: four repeat another row's cell, one is a report text, and one example, the D8 Pass on a `within` series, is run but printed only by its W0 twin\".\n")
w("| Statement | Contract | Measured | Note |")
w("| --- | --- | --- | --- |")
w("| rows of section 8 | 58 | 58 | same |")
w("| printed sentence cells (own + derived) | 168 (= 165 - 1 + 4) | 168 | same: 126 own + 42 derived |")
w("| printed cells in all | 169 | 170 (168 sentences + 2 D17 report slots); 169 if the D17 pair is one report text | the 11 pointer slots and the 2 `see the rows` slots are not cells in the contract's count (they hold no sentence of their own) |")
w("| report text | 1 | 2 slots (D17 Pass `a renderer test: a report text that holds every printed blocker line`, D17 Fail `the same text without the reversal line`) | one text, two slots |")
w("| textual repeats of another row's cell | 4 | **5** | D6-quantifier F2 = D10-reversal F1; D6-quantifier F3 = D10-reversal F2; D18 P1 = D18-agreement P1; D18 F1 = D18-agreement F1; **D15 P1 = D8 P1** (the same hypothesis sentence, fields and cites: \"Fewer new iOS players is one hypothesis ...\"). The first four are the four of the contract (my reading); the fifth looks overlooked. Rev 7 and rev 8 differ in section 8 only by three wording changes, no example changed (diff of the two files), so this is not a rev 8 effect |")
w("| the D8 Pass on a `within` series, run, not printed | 1 | 1 (not an export record; `work-ex-B/unprinted.B.json` holds my proposed record) | see section 5, issue 16 |")
w("| sentences run | 165 | **164** (168 - 5 repeats + 1 unprinted) | with 4 repeats the count is 165; the difference is the D15 P1 repeat |\n")
w("## 4. Derived cells (rule as printed, record cell)\n")
w("Cells built by the `as in Pass 1 but X` / `Pass N but X` / `with ... replaced` / `without ...` rule. `cell` is the slot number; the rule text is the cell's own.\n")
w("| cell | row | slot | rule as printed (cut at 150 characters) |")
w("| --- | --- | --- | --- |")
for s in S:
    if s["kind"] == "derived":
        w("| %d | %s | %s | %s |" % (s["cell"], s["row"], s["tag"], s["raw"][:150].replace("|", "/").replace("\n", " ")))
w("")
w("Printed sentences whose bracket is `as in the Pass but X` (typed fields = the base's except X; the text and the cites are the printed ones):\n")
w("| cell | row | slot | bracket (cut at 130 characters) |")
w("| --- | --- | --- | --- |")
import re
for s_ in S:
    if s_["kind"] == "own" and "(as in " in s_["raw"]:
        m = re.search(r"\((as in .*)$", s_["raw"].split(" — ")[0])
        w("| %d | %s | %s | %s |" % (s_["cell"], s_["row"], s_["tag"], (m.group(1).rstrip(")") if m else "?")[:130].replace("|", "/")))
w("")
w("Interpretations used when applying a rule (each is a choice the contract does not spell out):")
w("- `without X` for a clause removes the clause and the one separator next to it (`; ` before, `, and` before the last item), so that \"could not be checked, and the retention contrast has too few comparable cohort days\" becomes \"could not be checked\".")
w("- `the Pass` / `Pass N` with several Passes in the row: D13-F3F6 F1 -> its P1, F2 and F3 -> its P2; D19-lifecycle F1 -> P2, F2 -> P3; D18 F1 -> P1 (textual repeat), F2 and F3 -> P2; D8-range F1 and F2 -> P1, F5 -> P2; D13 F3 -> `Pass 2`.")
w("- A derived record keeps every typed field of its base except those the rule changes (`but short` changes only the fixture; the text and cites stay). `metric` and `age` are the base's and are not recomputed from changed cites: D5-metrics F1 (cell 40) and D2-counts F1 (cell 21) cite retention entries under the typed headline metric and age none, which is what their Fails say (`D5 metric differs`).")
w("- Text figures that a changed fixture would change (for example the `short` fixture's n of 4 in D8-noise F1) are given where the contract prints the sentence; for a derived cell the text is the base text with only the stated replacement.\n")
w("## 5. Open issues and ambiguities\n")
issues = [
 ("1", "The players' metric string is not in the contract (line 321: \"the players' metric\") nor in the case files. I used `players`, from the notation `[players]` (line 9). Affects cells 119-122 (D19-lifecycle)."),
 ("2", "Line 321 gives one `none` case for `metric` (a sentence that cites only `installs` entries). A sentence whose cites carry no metric (check, parameters, window, coverage, brief paragraph or premise entries only) takes the header's metric in this export, because the anchor Fail \"D1 cites nothing\" keeps it. If the oracle meant `none` there, 15 records change: cells 2, 5, 20, 22, 23, 27, 28, 29, 87, 88, 115, 125, 135, 139, 140."),
 ("3", "`segment` of a sentence that prints none: `all` when a cited family has a segment key, else `none`. The contract does not state the default (line 9 says only that a segment is written by its value). Records with `none`: 13."),
 ("4", "`rise` fixture (D13 P4, line 414): INST is four entries `installs.change_pct, days_below_base, first_day_below_base, window.length_days` (line 9), but on a rising series the entries are `days_above_base`, `first_day_above_base` (3.4, D13 installs). I resolved INST to the rise names; the cell says `cites F4C, INST`."),
 ("5", "D11 Fail (line 413, cell 51) is `the Pass but US; not iOS; cites range.current, ...`: the plain cites take the sentence's segment, so they name `range.current(US)`, `range.n(US)`, `range.median(US)`, `range.p_min(US)`; line 413 says a segment's range entry exists only for the total and for dimension values of a change-log scope, so these ids do not exist, which is the Fail (D1: every cited id exists). I kept them as such; typed `segment` is `country=US`."),
 ("6", "D8-range F5 (line 434, cell 98) `Pass 2 but not W0`: the sentence is the W0 sentence but declared W1; the cites are then the W0 entries of a W1 sentence. The notation has no window mark in a cite; I wrote `range.current@W0`, `range.n@W0`, `range.p_min@W0` (an addition of this export)."),
 ("7", "Several `the Pass` / `Pass 1` references where the row has more than one Pass: choices listed in section 4. Also D16 (line 463, cell 155) F2 `Pass 1 but cites without gate.state`: the D16 row's own Pass 1 cites no `gate.state` (cites `split.own_change_pct`), so the rule cannot apply literally; I read Pass 1 as Pass 1 of the D16-order row (the typed holdout that cites PA, cites minus `gate.state(ev5)`, 12 cites)."),
 ("8", "D6-quantifier F2 and F3 (line 430, cells 83, 84) print `as in the Pass but cites X` with the same text, cites and why as D10-reversal F1 and F2 (line 412, cells 48, 49). The literal `the Pass` of the D6-quantifier row is the iOS-share sentence (cell 81), which would give segment iOS and the headline metric; the printed sentences speak of D1 retention overall, so I took the fields of the D10-reversal Pass (segment all, retention metric, age 1) and counted them as textual repeats."),
 ("9", "Eleven pointer slots (`as D5`, ...) stand for a whole row; one record each, copying the first referenced example (`as D8 (a split_by investigation)` matches D8 P3 and P4; I took P3, which is also the base of the D15-placement Fail with fixture `tiny`)."),
 ("10", "`prior` is 4-tuples `[action, cause_kind, check, segment]` (T18 plan 3.4). A prior that is dropped (D16-order F4, cell 173) has a fifth element `dropped`. The tuple cannot carry the event the earlier sentence declares (CAMP names ev7, REL a release event); ACQ, CAMP, REL are the constants `[investigate, acquisition, read_source acquisition_calendar, platform=iOS]`, `[investigate, campaign, read_source marketing_calendar, platform=iOS]`, `[investigate, release_content, read_source release_notes, platform=iOS]`."),
 ("11", "`expect` is not printed in any cell. I derive it for typed `run_check` sentences from the text: holdout -> metric Daily active players, segment platform=iOS, relation none, within_days none, share_percent \"10\", duration_weeks \"2\"; the D16-support Fail keeps 10 and 2 (its text says 20%); the pause sentence (D16-campaigns F2) -> within_days \"14\", relation `inside_range` (from the support line of 9.4, \"back inside its usual range\"), share and duration none; `product_action` and `acts` -> null; D16 F1 (`Revert iOS 3.4 ...`, typed run_check) has no figure -> null, which is the Fail's point."),
 ("12", "D3 F1 (cell 28) `Pass 2 without the quotation marks around \"is it real\"`: the contract prints curly quotes in the rule and the Pass 2 text holds straight quotes; I removed the straight quotes."),
 ("13", "D16-free-text F2 (line 464, cell 159): `Pass 2 but cites the five check entries in place of gate.unread (18 cites)`: the 9 entries of PA without `gate.unread`, plus five `check` entries, plus the four of INST and `relation.lag_start` = 18. The five entries are not named in the cell; I named them from the five checks Pass 2's text lists as not checkable: `check.partial_window`, `check.late_arriving_data`, `check.definition_or_tracking_change`, `check.players_tie_out`, `check.parts_sum_to_total`."),
 ("14", "D16 text lengths: the typed holdouts are 436 characters and the free texts up to 581, over 400; line 319 gives 650 for a product action and line 7 defines a product action as a `run_check` or a `product_action`, so they are inside the cap. Only the two D1 Fails are over a cap (`ex-B.check.py` asserts this)."),
 ("15", "Revision marker: no `rev 8` or `changed in` line exists in the contract (grep); the rev 7 to rev 8 diff of section 8 (read-only against `base/`) shows three wording changes (`as in slice 1` to `the figure scanner of slice 1's plan tree`) and no example change."),
 ("16", "The unprinted D8 Pass on a `within` series (line 30): my reading is the sentence of D8-range F1 (\"The change of -7.99% is within the range of the 12 earlier changes; the smallest p this check can give with 12 earlier changes is 0.0769.\") with the W0 twin's cites (current, n, p_min, looks.m), fixture `within`, ok true. The figures the `within` fixture would print are not in the contract, so the figures of the case remain in the proposal; it is not part of the 179 records."),
 ("17", "D2 row (line 379, cells 6, 7) `see the rows`: no example; D17 (cells 132, 133): report text, no sentence; neither is a record."),
]
for n, t in issues:
    w("%s. %s" % (n, t))
w("")
w("Notes recorded while building (`work-ex-B/notes.B.json`):")
for lab, tag, note in NOTES:
    w("- %s %s: %s" % (lab, tag, note))
w("")
w("## 6. Not parsed\n")
w("No example cell failed to parse: every own slot passed `validate_own` (bracket tokens typed, cites present), every derived slot's replacement text was found exactly once, every pointer resolved. Cells without a record are the four of section 2 (two `see the rows`, two D17 report texts).\n")
w("## 7. Files\n")
w("- `ground/oracle-reuse/data/examples.B.json` (179 records), `ground/ex-B.check.py` (output: `OK`, 179 records, 79 Pass, 100 Fail), this file, `ground/ex-B.summary.json`.")
w("- Scratch (not for later writers): `ground/work-ex-B/` (`cells.py`, `lib.py`, `build_B.py`, `spec_B.py`, `mkmd.py`, `slots.B.json`, `notes.B.json`, `unprinted.B.json`).")
open(P + "ex-B.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(out))
