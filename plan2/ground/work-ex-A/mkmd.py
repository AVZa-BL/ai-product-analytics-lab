import json, sys, collections
sys.path.insert(0, ".")
import build
R = json.load(open(build.OUT)); meta = json.load(open("meta.json"))["meta"]
item2cell = {m["item"]: m["cell"] for m in meta}
G = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"

# per-row table over all 58 rows (document order)
rows = collections.OrderedDict()
for n, it in sorted(build.ITEMS.items()):
    k = (build.ROWSEC[it["line"]], it["line"], it["row"])
    d = rows.setdefault(k, dict(ip=0, if_=0, ptr=0, rep=0, rp=0, rf=0, der=0, rt=0, cells=[]))
    d["ip" if it["pf"] == "P" else "if_"] += 1
    if n in build.POINTERS: d["ptr"] += 1
    if n in build.REPORT_TEXT: d["rt"] += 1
for r, m in zip(R, meta):
    it = build.ITEMS[m["item"]]
    d = rows[(build.ROWSEC[it["line"]], it["line"], it["row"])]
    d["rp" if r["ok"] else "rf"] += 1
    d["rep"] += bool(m["repeat_item"])
    d["der"] += bool(m["derived"] and not m["repeat_item"])
    d["cells"].append(r["cell"])
sec = collections.OrderedDict()
for (s, line, row), d in rows.items():
    t = sec.setdefault(s, collections.Counter())
    t["rows"] += 1
    for k in ("ip", "if_", "ptr", "rt", "rp", "rf", "rep", "der"): t[k] += d[k]
tot = collections.Counter()
for t in sec.values(): tot.update(t)

L = []
w = L.append
w("# ex-A: export of the example sentences of contract section 8\n")
w("Reader A, independent of ex-B (no file of ex-B and no other export was opened). Source: `plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md` (626 lines, revision 8). Output: `oracle-reuse/data/examples.A.json` (168 records), checked by `ex-A.check.py`. Line numbers below are lines of the contract.\n")
w("## 1. Method\n")
w("1. `work-ex-A/extract.py` splits the section 8 tables on unescaped pipes outside backticks (8.1 to 8.6: 58 rows with a Pass and a Fail cell; 8.3's claim-kind table, the 8.7 battery and the 8.8 known passes have no Pass/Fail cells and are not exported; `battery` is false everywhere). Every row has the same column count.")
w("2. `work-ex-A/list.py` cuts each Pass and Fail cell at `<br>` into items: **183 printed items** (81 Pass, 102 Fail), one line each in `work-ex-A/items.txt`.")
w("3. `work-ex-A/lib.py` parses the bracket notation of contract line 9 (section; kind, default `describes`; `W0`; segment; event; cause/predicts/check; action; fixture; `after ACQ[, CAMP, REL]`; cites), expands the cite groups EVC, F4C, PA, INST (line 9; INST in its `rise` form with `days_above_base`, `first_day_above_base` for fixture `rise`), and applies the declared-segment and declared-event defaults to give `cites` (`family.stat(segment, event)`; `[D1]` suffix kept). `notation_cites` holds the same cites with the defaults left out, as the contract writes them.")
w("4. `work-ex-A/build.py` turns every item into a record. A cell with a full bracket is parsed (`fresh`). A cell that says `as in Pass N but X` or `the Pass but X` or `Pass N with A replaced by B` is built from its base record by the edits X (`D`, `PT` in the code). A cell whose text repeats another cell's text is a textual repeat (`rep`): all fields are copied from the original cell and `repeat_of` names its cell number. `work-ex-A/dump.py` writes the file with `ensure_ascii=False, indent=1`.")
w("5. `work-ex-A/verify.py` (run): for all 168 records `ok` equals the cell's Pass or Fail column, `why` equals the text after the dash of a Fail cell, `line` and `row` equal the table row, and for every cell that prints its sentence between quotes the record's `text` equals the printed sentence (0 differences). The text of a derived sentence (`Pass 1 with A replaced by B`) cannot be compared with a printed sentence; it is the base text with the stated edit.")
w("6. Cell numbers (`cell`) run 1 to 170 over the 170 printed cells that carry their own text; the two D17 cells hold numbers 122 and 123 but have no record, so the file holds 168 records. The 13 cells that print only a pointer have no number.\n")
w("Record fields: the 20 anchor keys in the order of the task, then `row` (`8.x <row name>`), `cell`, `line` (contract line of the row), `repeat_of` (cell number or null), `battery` (false), `notation_cites`. `id` is the rule id of the row (`D1`, `D1c` for the conclusions row; rows of 8.4 that name two ids join them with `+`: `D14+D15`, `D9+D13`). The first four records equal the old anchors (D1 Pass, D1 Fail `cites nothing`, D1 Fail `text over the cap`, D1c Pass), as `ex-A.check.py` asserts.\n")
w("## 2. Counts per contract section\n")
w("| section | rows | printed items (Pass/Fail) | pointer-only cells | report-text cells | records (Pass/Fail) | textual repeats | derived by `as in Pass N but X` |")
w("| --- | --- | --- | --- | --- | --- | --- | --- |")
for s, t in sec.items():
    w(f"| {s} | {t['rows']} | {t['ip']+t['if_']} ({t['ip']}/{t['if_']}) | {t['ptr']} | {t['rt']} | {t['rp']+t['rf']} ({t['rp']}/{t['rf']}) | {t['rep']} | {t['der']} |")
w(f"| total | {tot['rows']} | {tot['ip']+tot['if_']} ({tot['ip']}/{tot['if_']}) | {tot['ptr']} | {tot['rt']} | {tot['rp']+tot['rf']} ({tot['rp']}/{tot['rf']}) | {tot['rep']} | {tot['der']} |\n")
w(f"Of the {tot['rp']+tot['rf']} records, {tot['rep']} are textual repeats of another record, so {tot['rp']+tot['rf']-tot['rep']} are distinct sentences: {sum(1 for m in meta if not m['derived'] and not m['repeat_item'])} are printed in full with their own bracket and {tot['der']} are derived (41 print the sentence and derive only fields and cites; 42 also derive the sentence text from the base). 55 of the 58 rows have records; the three rows without a record are D2 (8.2, line 379: both cells point to the rows below), `D13, slots` (8.3, line 416: both cells are pointers) and D17 (8.5, line 454: both cells are report texts).\n")
w("Per row (document order; `P/F` printed items; `ptr` pointer-only cells; `rec` records Pass/Fail; `rep` textual repeats; `der` derived cells; `cells` the record cell numbers):\n")
w("| row | line | P/F | ptr | rec | rep | der | cells |")
w("| --- | --- | --- | --- | --- | --- | --- | --- |")
for (s, line, row), d in rows.items():
    c = d["cells"]
    w(f"| {s} {row} | {line} | {d['ip']}/{d['if_']} | {d['ptr']+d['rt']} | {d['rp']}/{d['rf']} | {d['rep']} | {d['der']} | {(str(c[0])+'-'+str(c[-1])) if c else '-'} |")
w("")
w("## 3. Cells that could not be parsed into a record\n")
w("15 of the 183 printed items have no record.\n")
w("| line | row | cell | what it prints | why no record |")
w("| --- | --- | --- | --- | --- |")
for n in sorted(build.POINTERS | build.REPORT_TEXT):
    it = build.ITEMS[n]
    why = "a renderer test: the cell is a report text, not a model sentence (D17); no typed fields" if n in build.REPORT_TEXT else "prints only a pointer to other cells; it adds no sentence of its own"
    w(f"| {it['line']} | {build.ROWSEC[it['line']]} {it['row']} | {'Pass' if it['pf']=='P' else 'Fail'} | {it['raw'].strip()[:90].replace('|','/')} | {why} |")
w("\nPointer reading: `as D5`, `as D2, counts`, `as D4`, `as D9`, `as D10`, `as D13`, `as D16, order`, `as D8 (a split_by investigation)` are references to the Pass of another row; none is a sentence the row adds, and none is a textual repeat in the sense of the contract (the other cell is printed once and the pointer prints no sentence). If a later reader wants them as records, the referent is the row named in the pointer.\n")
w("## 4. The comparison with contract line 30\n")
w("Contract line 30: \"165 sentences run, in 58 rows of section 8; the tables print 169 cells: four repeat another row's cell, one is a report text, and one example, the D8 Pass on a `within` series, is run but printed only by its W0 twin\".\n")
w("| statement | line 30 | counted here | command or reading |")
w("| --- | --- | --- | --- |")
w("| rows of section 8 | 58 | 58 | `count.py`: 2+12+15+17+4+8 |")
w("| printed cells with text | 169 | 170 | 183 printed items minus 13 pointer-only cells (`items.txt`, `build.py`); the two D17 cells are among the 170 |")
w("| cells that repeat another row's cell | 4 | 5 | D15 Pass 1 = D8 Pass 1; D18 Pass 1 and Fail 1 = the two `Premise agreement` cells of 8.4; `Quantifier` Fail 2 and Fail 3 = `D10, reversal` Fail 1 and Fail 2 (cells 46/78, 47/79, 113/124, 114/128, 117/131 in `repeat_of`) |")
w("| report text | 1 | 1 or 2 | the D17 Pass is a report text; the D17 Fail is the same text without the `reversal` line, also a report text; neither is a sentence with typed fields |")
w("| hidden example | 1 | 1 (not printed, not exported) | the D8 Pass on a `within` series; see below |")
w("| sentences run | 165 | 165 only if the D17 Fail counts as a run sentence | 170 - 5 repeats - 1 (D17 Pass) + 1 hidden = 165; with both D17 cells excluded: 170 - 5 - 2 + 1 = 164 |\n")
w("So the contract's three printed numbers (169, 4, 165) cannot all be reproduced: I find one more printed cell and one more repeat than line 30 says, which cancel in the total of 165 only if the D17 Fail is counted as a run sentence and the D17 Pass is not. Rev 7 of the design is not available here (`plan2/contract/CONTRACT.md.rev7` is the interface contract for task writers, a different document), so I cannot say which cell rev 8 added or whether the 169 and the 4 of line 30 predate it (unverified guess: a repeat cell was added in rev 8 without the counts being updated). This is an open issue, not a choice.\n")
w("**The hidden example.** The D8 Pass on a `within` series is run but not printed as a cell (line 30); its W0 twin is printed: cell 87, the Pass 2 of `Range phrases (D8)` (line 434, W0, \"The change of the base window, 0.14%, is within the range of the 11 earlier changes; ...\"). I did not export it. My reconstruction, not in the contract: the same row's Fail 1 (cell 88, \"The change of -7.99% is within the range of the 12 earlier changes; the smallest p this check can give with 12 earlier changes is 0.0769.\", cites `range.current, range.n, range.p_min, looks.m`, W1, segment all) is refused on the case only because the total's position there is `beyond_all` (problem `D8 phrase against the position`); on fixture `within` (the total's `range.position` is `within`, line 22) the same sentence is the missing Pass, `ok` true, `section` `what_moved`, `kind` `describes`.\n")
w("## 5. Cells derived by the `as in Pass N but X` rule\n")
w("`cell <- base cell`; `fields` = the cell prints its sentence and the record takes typed fields and cites from the base with the changes X; `text` = the sentence too is the base sentence with the printed edit. Base cell numbers are cell numbers of this file.\n")
f, t_ = [], []
for r, m in zip(R, meta):
    if m["repeat_item"] or not m["derived"]: continue
    raw = build.ITEMS[m["item"]]["raw"]
    b = item2cell.get(m.get("base"), "?")
    (f if raw.startswith("“") else t_).append(f"{r['cell']}<-{b}")
w("- fields (" + str(len(f)) + "): " + ", ".join(f))
w("- text and fields (" + str(len(t_)) + "): " + ", ".join(t_) + "\n")
w("Derived records keep the base's `metric` and `age` literally, and the base's `others`; they are not re-computed from the new cites. Where the new cites then disagree with a kept value (the cite-based default would differ), the cells are 19 (D2 counts Fail: base metric Daily active players, cites carry `[D1]`), 38 (D5 metrics Fail: same) and 81 (Counterfactual Fail: kept retention metric, cites only `movement.change_pct`). See open issue 11.\n")
w("## 6. Conventions\n")
w("- `metric`: the header metric `Daily active players` for a sentence about the headline; `D1 retention of installs` (the retention metric of the case, contract line 11) when a cite has `[D1]` or starts with `retention.` or `contrast.`; `?` for a sentence on `lifecycle` entries (cells 109 to 112): the contract names that metric only by the notation token `[players]` (line 9) and gives no name (7.1 row, line 321), so the metric is not stated; `none` for a sentence that cites only `installs` entries and `window` (7.1 `metric` row, line 321). Sentences that cite no metric-carrying entry (cells 2, 5, 18, 20, 21, 25, 26, 27, 82, 106, 115: no cites, or only `coverage`, `check`, `parameters` or `window`) take the header metric, as the old anchor 2 (`D1` Fail, cites nothing) does; the contract is silent.")
w("- `age`: the string `1` for a sentence with `[D1]` cites (key value `age=\"1\"`, line 9), `none` otherwise (7.1 `age` row, line 325).")
w("- `segment`: the enum form `platform=iOS`, `country=US`, `platform=iOS;country=US`, `tier=2`, `all`.")
w("- `prior`: one entry `[action, cause_kind, check, segment]` per earlier `investigate` sentence named after `after` (ACQ, CAMP, REL as defined in line 9; segment platform=iOS), in the order named; an earlier sentence the cell marks as dropped carries a fifth element `\"dropped\"` (D16 order Fail with `after ACQ (dropped after two repairs)`, cell 162; the old harness leaves a dropped prior out, so a consumer should do the same).")
w("- `others`: null except where the cell is a conclusions sentence (D1c: `others` = the sentence's own cites, as the old anchor has it; the D1c Fail inherits the Pass's).")
w("- `expect` (7.1 `expect` row, line 329: `run_check` only): filled for the `run_check` sentences whose text states the figures (holdout: share 10, duration 2, relation none, within_days none; the pause sentence, cell 167: within_days 14 from `within 14 days`, share and duration none, and `relation` written `?` because the sentence does not say inside_range or outside_range and the contract does not give it for the pause example; the `expect figure` Fail has share 20); `relation` is `none` in the holdout cells because those sentences state no range comparison (`none` is the 7.1 value for unused, line 314); null for every other record, including the rollback Fail (cell 143), whose text states no figure. Metric and segment are the sentence's.")
w("- `windows`: `W1` except where the cell says `W0`; `none` is never used. `fixture`: `case` unless the cell names one.")
w("- Fail `why` is the text after the dash of the cell, starting with the problem code (`D14 causal`). Pass `why` is empty.\n")
w("## 7. Ambiguities (each is also in open_issues of the summary)\n")
amb = [
 "Metric name of the players' metric (lines 9 and 321): the contract gives only the token `[players]`; cells 109 to 112 (line 443, `lifecycle` cites such as `lifecycle.new[players]`) carry `metric` `?`.",
 "`age` value for `[D1]`: line 9 says `[D1]` is the key `age=\"1\"`; the 7.1 `age` row (line 325) says only 'the declared ages, none'. Used `1`.",
 "`check.(all)` (cell 18, line 386; entry defined on line 130 with the stats `n_passed`, `n_failed`, `n_not_checkable`): the cell cites `check.(all)` without naming a stat. The sentence ('3 checks could not be run ...') implies `n_not_checkable`; the record keeps `check.(all)` as printed and I did not add a stat.",
 "Metric of a sentence that cites no metric-carrying entry (see section 6): the contract is silent; header metric used.",
 "Record ids of the D1 rows repeat (`D1`, `D1`, `D1`): the check asserts uniqueness of `(row, cell)` and one id per row, not of `id`. Rows that name two ids (line 437 `D14, D15`; line 439 `D9, D13`) have the ids joined with `+`.",
 "Line 463, D16 Fail 2 `Pass 1 but cites without gate.state`: Pass 1 of that row is an `investigate` sentence that never cites `gate.state`. I based the Fail on the typed `run_check` of `D16, order` Pass 1 (cell 156) minus `gate.state` (12 cites), and I derive the sentence from that Pass (cell 144).",
 "Line 467, `D16, closed event` Fail 2 (`Pass 1 with 4 replaced by 2 (as in Pass 1 but ev2; not ev5 ...)`): the digit 4 also occurs in `14 days` (the parameter L); I read the replacement as the event name `iOS 3.4` to `iOS 3.2` only (cell 169), because the bracket says `ev2; not ev5` and the problem code gives ev2's distance (46 days). 'Pass 1' is read as Pass 1 of `D16, order` (cell 156), since the Pass cell of this row (line 467) is the pointer `as D16, order`.",
 "D16 free-text Fail 1 and the `closed event` Fail 1 (lines 464, 467): 'without \"and the retention contrast has too few comparable cohort days\"': I removed `, and the retention contrast has too few comparable cohort days` including the comma, leaving `...could not be checked.`.",
 "Line 455, D18 Fail 2 and Fail 3 `as in the Pass` (the sentence 'The new tutorial of iOS 3.4 caused the fall.'): the row has two Pass cells; I took Pass 1 (cites `premise.size_agrees`, `movement.change_pct`) as the base.",
 "Line 430, `Quantifier` row, 'as in the Pass but cites ...': literally that would give segment iOS and the headline metric; the two Fail sentences are word for word the `D10, reversal` Fails (line 412), so I treat both as textual repeats with segment all, retention metric, age 1.",
 "Derived records keep the base's `metric` and `age` even where the new cites disagree (cells 19, 38, 81, section 5).",
 "`retention.definition[D1]` is kept bare, as the contract's example cites write it (cells 38, 42, 44, 63, 97 to 99, 133 are iOS or Android sentences and still cite it without a segment). My reading: the definition entry belongs to the metric, not to a segment; if the default of line 9 applied to it the cite would read `retention.definition(iOS)[D1]`. The contract does not say.",
 "`expect` (line 329): derived from the sentence text for the `run_check` cells only; whether the old oracle gave `null` for all of them I cannot read from the contract; the rollback Fail (cell 143, line 463) has null. In cell 167 (pause, line 466) `expect.relation` is `?`; in the holdout cells it is `none`, which is my reading of `none when unused` (line 314).",
 "A dropped prior is a fifth element `\"dropped\"`: my own representation; the contract and the old plan write only the 4-tuple.",
 "`others` of the D1c Fail (cell 5, line 373) is inherited from the D1c Pass (`movement.change_pct`).",
 "The 13 pointer-only cells and the 2 D17 cells have no record (section 3). Whether a later consumer wants records for the pointers is for it to decide; the pointer names the referent row.",
 "`dim` is not a field of the records: the notation carries no dimension for a sentence, only its segment.",
 "D13 `F3`/`F6` Fails and the D19 `Retention and lifecycle` rows say `Pass 2`, `Pass 3` of their row (lines 415, 443): taken as the Nth Pass cell in the order printed in the row.",
 "The `rise` fixture's INST group is the rise form (`days_above_base`, `first_day_above_base`), as the fixture table (line 22) says.",
 "The hidden `within` Pass (section 4) is not exported.",
 "Rev 7 of the design contract is not available; no marker of a change between rev 7 and rev 8 appears in section 8 (grep for `rev 8`, `changed in`: none).",
 "Counts: 170 printed cells and 5 repeats against 169 and 4 on line 30 (section 4).",
]
for i, a in enumerate(amb, 1): w(f"{i}. {a}")
w("")
w("## 8. Checks run\n")
w("- `python3 work-ex-A/verify.py`: `verified 168 records; text diffs 0`.")
import subprocess
chk = subprocess.run(["python3", G + "/ex-A.check.py"], capture_output=True, text=True).stdout.strip().replace(G, "<ground>")
w("- `python3 ex-A.check.py` (keys and key order, one id per row and unique (row, cell), why empty iff ok, every enum inside the closed sets of 7.1 and 9.1 to 9.3, cite form, the four anchor records), output:\n\n```\n" + chk + "\n```")
w("- Not checked: the sentences were not run through any checker (this export is data only); the figures in the sentences were not recomputed from the case; derived sentence texts are not compared with a printed sentence; cites were not compared with the entry ledger of the package.")
open(G + "/ex-A.md", "w").write("\n".join(L) + "\n")
print(len(L), "lines;", dict(tot))
