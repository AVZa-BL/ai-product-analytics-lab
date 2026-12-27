import json, collections, re
from mapping import *
G = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/'
E = json.load(open(G + 'oracle-reuse/data/examples.json'))
U = json.load(open(G + 'unresolved_cites.json'))
diffs = json.load(open('diffs.json'))
why_un = json.load(open('why_unsettled.json'))
Ecell = {r['cell']: r for r in E if r['cell'] is not None}
def q(x): return json.dumps(x, ensure_ascii=False)
def clip(s, n=60): s = str(s); return s if len(s) <= n else s[:n] + '...'
out = []
w = out.append

w('# reconcile: examples.A.json against examples.B.json, and the cite resolution')
w('')
w('Contract = `docs/design/2026-12-02-analyst-iv-diagnose-contract.md`, revision 8, cited as "contract line N". Files: `oracle-reuse/data/examples.json` (the result), `unresolved_cites.json`, `oracle-reuse/data/examples.check.py`, `examples.check.out`. Scripts and scratch: `work-reconcile/`.')
w('')
w('## 1. What was compared')
w('')
w('A has 168 records, B has 179. B keeps 11 extra records for the cells that only point at another row (listed in section 5); without them both hold 168 records keyed by (contract line, Pass or Fail, n-th of that kind on the line), and the two key sets are identical (run: `align.py`, 168 and 168, no key on one side only).')
w('')
w('On those 168 records A and B agree on these fields in every record: `text`, `ok`, `why`, `section`, `kind`, `windows`, `event`, `age`, `cause_kind`, `predicts`, `check`, `action`, `fixture`, `others`, `prior`, `row`, `battery`. They differ on `id`, `cell`, `repeat_of`, `notation_cites`, `segment`, `metric`, `expect`, `cites`. Number of records that differ per field (run: Counter over the 168):')
w('')
c = collections.Counter(d['field'] for d in diffs)
w('| field | records |'); w('| --- | --- |')
for f in ('id', 'cell', 'repeat_of', 'notation_cites', 'segment', 'metric', 'expect', 'cites'):
    w(f'| `{f}` | {c[f]} |')
w('')
w('Independent check of the agreed fields: I split the tables of section 8 myself (58 rows, 183 Pass or Fail items), parsed the 126 printed sentences and their brackets (`work-reconcile/extract.py`, `parse_items.py`, `myparse.py`) and compared them with A and B. All 126 printed sentences are present in both; for the 82 items whose bracket is a full bracket, section, kind, window, event, cause/predicts/check, action, fixture and declared segment equal A and B (0 differ). `why` equals the text after the dash of the contract cell in all 168 (0 differ). The 42 derived records (the cells "as in the Pass but ..." and the like) are the same text in A and B; I read the derived texts against the rule of each cell (section 2.8 of this file lists the ones that need a reading).')
w('')
w('## 2. Every difference, with the answer from the contract')
w('')
w('### 2.1 `id` (112 records, 41 contract rows)')
w('')
w('A writes the rule id (`D2`, `D13`, `D14+D15`, ...), which repeats across rows. B writes one code per contract row. The first column of every table of section 8 is headed "Id" (contract lines 370, 377, 404, 450, 459: `| Id | Rule | Pass | Fail |`) and holds the row label, for example `D2, direction word` (line 380). The anchor file has one id per row (`D1`, `D1c`). The answer: `id` is the row\'s code of B, which is the row label of the Id column cut to a code; the rule id stays the prefix of the code and of `why` (the Fail text after the dash starts with the rule id, for example `D2 figure`). Where one label holds two rules, B\'s code takes the row label (see the table).')
w('')
w('| contract row label (A `row`) | A id | B id | records |'); w('| --- | --- | --- | --- |')
rows = collections.OrderedDict()
for k in sorted(KA, key=lambda k: KA[k]['cell']):
    a, b = KA[k], KB[k]
    if a['id'] != b['id']:
        rows.setdefault((a['row'], a['id'], b['id']), []).append(b['cell'])
for (row, ia, ib), cells in rows.items():
    w(f'| {row} | {ia} | {ib} | {len(cells)} (cells {cells[0]} to {cells[-1]}) |')
w('')
w('The 56 records where A and B agree on `id` are the rows whose label is the rule id itself (D1, D1c, D3, D4, D5, D7, D8, D9, D10, D11, D13, D15, D16, D18: one row each, with one or more Pass and Fail cells); there the id is that string. The 41 rows of the table above are the rows of the other rule ids (a label with a word, `D2, direction word`, or two rules).')
w('')
w('### 2.2 `segment` (12 records)')
w('')
w('A wrote `all`, B wrote `none` where the sentence cites no entry that has a `seg` key (only `check`, `parameters`, `window`, `coverage`, brief paragraphs or `premise` entries). Quotes: contract line 406 (D5): "Each declared segment and event is carried by a cited entry (its `seg` or `ev` key, or the scope of a cited event description)" and "`seg` equal or `all`; a key an entry lacks is exempt (brief paragraphs, `parameters`, `coverage`...". A declared `all` has no cited entry that carries it, so a Pass cannot declare `all` (a Pass passes every check, contract line 8: "A Pass sentence passes every check, not only its own"); `none` is in the enum of line 323 (`all`, each `dimension=value`, ... , none). For the derived cells, contract line 9: "`(as in Pass 1 but X)` keeps the typed fields and the cited entries of that sentence but for the changes X (`not F` drops a field ...)": the field is inherited from the Pass, and a dropped field reads `none`. Answer: B\'s `none` in all 12. (The contract does not state a default segment for a bracket that names none; this is the reading, listed in open issues.)')
w('')
w('| line | A cell | B cell | record | A | B | bracket of the cell | answer |'); w('| --- | --- | --- | --- | --- | --- | --- | --- |')
for d in diffs:
    if d['field'] != 'segment': continue
    k = (d['line'], d['pf'], d['nth']); i = mapping[k]
    br = i.get('bracket') or i['raw']
    w(f"| {d['line']} | {d['cellA']} | {d['cellB']} | {KB[k]['id']} {d['pf']}{d['nth']} | `{d['A']}` | `{d['B']}` | {clip(br, 90)} | `none` |")
w('')
w('Cell B21 (line 386 F1, D2-counts F1) cites `movement` entries whose `seg` is `all`, while it inherits `none` from the Pass: allowed by "`seg` equal or `all`" (line 406); both `all` and `none` pass D5 there; the inherited field decides (line 9).')
w('')
w('### 2.3 `metric` of the lifecycle sentences (4 records): NOT SETTLED')
w('')
w('Line 443 (D19 row), Pass 2 and Pass 3 and Fail 1 and 2 cite `lifecycle[players]` entries. A wrote `?`, B wrote `players`. The contract names the metric only by the token `[players]` (line 9: "`[players]` the players\' metric"), by "the players\' own name" (line 141, the `lifecycle` family) and "the players\' metric" (line 321, the `metric` field); no line gives the string. I do not choose between the readers: the four records carry `"unsettled": true`; the value written is B\'s `players` only so that the field is a string, and the `metric` key of the built `lifecycle` locations of these records is the same working value.')
w('')
w('| line | A cell | B cell | record | A | B |'); w('| --- | --- | --- | --- | --- | --- |')
for d in diffs:
    if d['field'] != 'metric': continue
    k = (d['line'], d['pf'], d['nth'])
    w(f"| {d['line']} | {d['cellA']} | {d['cellB']} | {KB[k]['id']} {d['pf']}{d['nth']} | `{d['A']}` | `{d['B']}` |")
w('')
w('### 2.4 `expect` (1 record)')
w('')
w(f"Line 466, Fail 2 (the pause sentence; A cell 167, B cell 178). A wrote `relation: \"?\"`, B wrote `relation: \"inside_range\"`; everything else in `expect` agrees (`within_days` `14`, `share_percent` `none`, `duration_weeks` `none`). Contract line 329: `relation: inside_range / outside_range / none`; line 575: \"The support line of an allowed `run_check` is written by code from `expect`: for `rollback` and `pause`, \\\"support: `<metric>` for `<segment>` is back inside its usual range within `<within_days>` days\\\"\". The sentence itself says \"pause of iOS paid acquisition pause and read the move within 14 days\" and names no relation; the support line for a pause reads \"back inside its usual range\", which is `inside_range`. Answer: `inside_range`. It is a reading of line 575 against line 329, not a printed value; listed in open issues.")
w('')
w('### 2.5 `cites` (5 records)')
w('')
w('| line | A cell | B cell | record | A | B | answer |'); w('| --- | --- | --- | --- | --- | --- | --- |')
ans = {
 (415, 'P', 2): 'same entry. Line 415 (D13, F3 and F6): "US Thanksgiving is dated 2026-11-26, 1 day after the onset of the total." with bracket `coincides, coincides, ev6; cites event.ev6, relation.in_window, coverage.caveat, relation.lag_start`: the sentence is about `the total`, so the relation entry read is the `all` series (`seg="all"`, `ev="ev6"`); line 9 leaves the segment out "when they are the sentence\'s declared ones", and the declared segment of the sentence is `none`/total. Built: `relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"all\"|ev=\"ev6\"|stat=...`.',
 (415, 'F', 2): 'as the line above (as in the Pass).',
 (415, 'F', 3): 'as the line above (as in the Pass).',
 (434, 'F', 5): 'B. Bracket: "Pass 2 but not W0 — D5 window differs"; Pass 2 is the sentence "The change of the base window, 0.14%, is within the range of the 11 earlier changes ..." (`range, W0; cites range.current, range.n, range.p_min, looks.m`). "Pass 2 but not W0" changes the declared window to W1 and keeps the cites (line 9), which are the W0 entries; D5 (line 406) "`metric`, `win`, `ev`, `age` equal" then fails: that is the code `D5 window differs`. So the three `range` cites are the W0 entries (`win="W0"`) and `looks.m` has no window. `@W0` is B\'s own mark, not contract notation.',
 (464, 'F', 2): 'NOT SETTLED (order only). Both hold the same five `check` entries (partial window, late-arriving data, definition or tracking change, players tie-out, parts sum to total) in place of `gate.unread`. Line 464 says "Pass 2 but cites the five `check` entries in place of `gate.unread` (18 cites)" and names neither the entries nor an order; line 23 (`lean`) says only "`parts_sum_to_total` and `players_tie_out` `not_checkable` (five checks in all)". A follows the order of the words of Pass 2\'s text (players tie-out, then parts sum to total); B follows the order of the checks in section 6 (lines 303 and 306: parts_sum_to_total, players_tie_out). The set and the count (18) do not change the outcome of the example (D1 too many cites). The record carries `unsettled`; the list is written in A\'s order.',
}
for d in diffs:
    if d['field'] != 'cites': continue
    k = (d['line'], d['pf'], d['nth'])
    A_ = ', '.join(d['A'])[:70]; B_ = ', '.join(d['B'])[:70]
    w(f"| {d['line']} | {d['cellA']} | {d['cellB']} | {KB[k]['id']} {d['pf']}{d['nth']} | {clip(A_,70)} | {clip(B_,70)} | {ans[k]} |")
w('')
w('### 2.6 `cell` and `repeat_of` (163 and 5 records)')
w('')
w('A numbers the text cells 1 to 170 and leaves the pointer cells and the D17 pair without a number; B numbers every printed Pass or Fail item 1 to 183 in the document order of section 8, pointer cells included. `cell` is a bookkeeping number, not a contract statement; no contract line gives one. Answer: B\'s numbering, because it is a function of the contract text alone (the n-th Pass or Fail item of section 8). `repeat_of` follows it. The five repeats (same text, same typed fields, same cites; both readers found five, not the contract\'s four, see section 6):')
w('')
w('| record | A cell | B cell | A repeat_of | B repeat_of |'); w('| --- | --- | --- | --- | --- |')
for d in diffs:
    if d['field'] != 'repeat_of': continue
    k = (d['line'], d['pf'], d['nth'])
    w(f"| {KB[k]['id']} (line {d['line']}) | {d['cellA']} | {d['cellB']} | {d['A']} | {d['B']} |")
w('')
w('The harness skips the records with `repeat_of` set: each repeats the sentence of another record that is run; running both would run one sentence twice.')
w('')
w('The `cell` of every record, A against B, is in the table of section 2.1 (the B cell numbers) and in `work-reconcile/diffs.json` (all 163 pairs). Check: the 163 A cells and 163 B cells map one to one in document order (run).')
w('')
w('### 2.7 `notation_cites` (66 records)')
w('')
w('A writes the cites in the notation of contract line 9 (`family.stat(segment, event)`, the groups EVC, F4C, PA, INST kept, defaults left out, and for a derived cell the result of applying the cell\'s rule). B writes, for a derived cell, the rule text of the bracket (for example `as in the Pass`, `Pass 2 but not W0`) and for the pointer cells the pointer. Answer: A\'s form. Line 9 defines this notation, and the field is meant to be the cites, not the rule. `cites` (the full locations) are built from the explicit lists, which agree except in the five records of section 2.5. Every record with a difference (A, then B):')
w('')
w('| B cell | record | A | B |'); w('| --- | --- | --- | --- |')
for d in diffs:
    if d['field'] != 'notation_cites': continue
    k = (d['line'], d['pf'], d['nth'])
    w(f"| {d['cellB']} | {KB[k]['id']} {d['pf']}{d['nth']} | {clip('; '.join(d['A']), 110)} | {clip('; '.join(d['B']), 110)} |")
w('')
w('### 2.8 Readings that A and B share (no difference, but the contract is not explicit)')
w('')
w('Listed in open issues (section 8): the default segment of a bracket, the metric of a sentence whose cites carry another metric (cells B21, B38, B86), the `age` of the derived Fails, the shape of `prior`, the `expect` of the Fail with the support line (`10`/`2` kept while the text says 20%), the `windows` default, the straight quotes of D3 F1, the base of "Pass 1 but cites without gate.state" (the D16 row has no gate.state in its Pass 1), the read of "4 to 2" in D16 closed F2, and the Fails whose typed fields also break another rule (not an issue: contract line 8, "a Fail sentence is refused by the rule named in its row (and may be refused by others as well)").')
w('')
w('## 3. The cites: how they were resolved')
w('')
w('Built with `analyst_iv_diagnose.locations.make` (the ref venv, run `work-reconcile/build_final.py`), never by string concatenation, from the explicit cite list of each record (A\'s `cites`, equal to B\'s after the five differences above), the sentence\'s window, and the rules:')
w('')
w('- `[D1]` is `age="1"` with metric `D1 retention of installs`; no tag is the headline `Daily active players`; `[players]` is `players` (section 2.3).')
w('- `movement`: `seg="all"`. `split`: `dim` is the dimension of the segment (`platform`, `country`, `tier`, `(crossed)` for `platform=iOS;country=US`); a statistic of the dimension itself (`reversal`, `mix_effect_pp`, `rate_effect_pp`) takes `seg="all"` and `dim="platform"` (the dimension named in the sentence, "By platform"). `range`, `candidates`, `relation`, `contrast`, `installs`: the segment is the one named in the cite; `installs` of a segment carries `dim="platform"` as in the fixtures; its `all` row has no `dim`.')
w('- `relation`: metric is the headline; the segment is the series the event\'s scope is read on (iOS for ev2, ev5, ev7, Android for ev1 and ev4, `all` for ev3 and ev6); `(ev6)` alone means `all`.')
w('- `check.(all)` is `check|name="(all)"|stat="n_not_checkable"` (the figure 3 of the counts sentence; line 9 does not name the statistic); other `check.<name>` is `stat="state"`. `parameters.share_percent`, `duration_weeks`, `within_days`: `stat="list"`; `L`, `p_reference`: `stat="value"` (line 9: `"list"` or `"value"`). `event.ev5` is `stat="description"`, `event.start` `stat="start"`; `window.<stat>` takes the sentence\'s window; `retention.definition[D1]` is `win="W1"`, `age="1"`, `seg="all"`.')
w('- `brief paragraph 2` stays the string `paragraph 2`, the `location` that the parsed brief entries E1 and E2 carry in the case ledger (`case_ledger.json`, file `brief.md`).')
w('')
w('Lookup: `case_ledger.json` (148 entries; 8 of the 18 families exist at T17: parameters 20, window 10, check 10, movement 4, split 54, range 18, looks 5, premise 7; plus the 2 brief paragraphs and 18 header lines). For a ledger-recipe fixture (`short`, `tiny`, `within`, `lean`, `ratio`, `weekcohorts`, `installs_up`, `installs_small`, `rise`) the case ledger edited by the fixture\'s puts and removes from `fixtures.json` (a put of an absent entry creates it; a remove that matches nothing is ignored). A data-recipe fixture (`partial_failed`, `noretention`, `tier`, `daypair`, `retention6w`, `campaign_logged`) is looked up in the case ledger; for `tier` the inferred put of `fixtures.json` (`split|...|dim="tier"|seg="tier=2"|stat="own_change_pct"`, precision `inferred`) is added, because the one record of that fixture cites nothing else.')
w('')
tot = sum(len(r['cites']) for r in E)
w(f'Result: {tot} cites in the {len(E)} records ({len(set(c for r in E for c in r["cites"]))} distinct); {tot - len(U)} resolve, {len(U)} do not ({len(set(u["location"] for u in U))} distinct locations). A cite that does not resolve stays in `cites` (as built) and its notation is in the record\'s `cites_unresolved`; the detail (record id, notation, built location, reason) is in `unresolved_cites.json`. Reasons:')
w('')
rg = collections.Counter(re.sub(r'\s*\(.*', '', u['reason'])[:70] for u in U)
w('| reason | cites |'); w('| --- | --- |')
for k, v in rg.most_common(): w(f'| {k} | {v} |')
fam = collections.Counter((u['location'].split('|')[0] if '|' in u['location'] else 'paragraph') for u in U)
w('')
w('By family: ' + ', '.join(f'{k} {v}' for k, v in fam.most_common()) + '.')
w('')
w('Cites that resolve to a withheld entry: one. Cell 42 (D9 F1, "as in the Pass but Android ...") cites `split.share_of_change(Android)`, which is E82 of the case ledger; E82, E115 and E118 (shares under `share_floor`) exist in the ledger with `withheld` true. The cite resolves (the entry exists); that the entry is withheld is the point of the Fail (line 410: "which must not be withheld, so a segment under the floor gets no share words"; code "D9 withheld share"), so it is not listed as unresolved.')
w('')
w('The D11 cites (cells 50 and 51, `range.*(iOS)` and `range.*(US)`): line 413 says a segment\'s `range` entry "exists only for the total and for dimension values that appear in a change-log scope", so by the contract iOS has one (scope of ev2 and ev5) and US has none (that is the Fail, "D11 no range entry for the segment"); at T17 the case ledger holds the total series only, so both do not resolve and carry the reason "range holds the total series only at T17". At the stage that builds the segment series, iOS must resolve and US must still not.')
w('')
w('## 4. UNSETTLED records')
w('')
w('Each line below starts with `UNSETTLED`; `examples.check.py` reads these lines and asserts that the set equals the set of records with `"unsettled": true`.')
w('')
for k in sorted(KA, key=lambda k: KB[k]['cell']):
    pass
for r in E:
    if r.get('unsettled'):
        token = f"{r['id']}@{r['cell'] if r['cell'] is not None else 'hidden'}"
        key = f"{r['id']}#{r['cell'] if r['cell'] is not None else 'hidden'}"
        w(f"UNSETTLED {token}  (line {r['line']}): " + '; '.join(why_un[key]))
        w('')
w('The hidden record: contract line 30 says "one example, the D8 Pass on a `within` series, is run but printed only by its W0 twin". It prints no text. Both readers proposed the F1 sentence of the range-phrases row on the `within` fixture, because the `within` recipe (line 17: "the total\'s `range.position` is `within`") changes only the position, so `current` -7.99, `n` 12 and `p_min` 0.0769 stay: "The change of -7.99% is within the range of the 12 earlier changes; the smallest p this check can give with 12 earlier changes is 0.0769." (range; cites `range.current, range.n, range.p_min, looks.m`; fixture `within`). That is the Fail of line 434 F1 on the case fixture, and the Pass on `within`. It is the last record, `cell` null, `line` 434; it is in `examples.json`, not in a separate file.')
w('')
w('## 5. Cells without a record')
w('')
w('Pointer cells (11): the cell holds only "as D<n>"; the sentence is Pass 1 of the row it names. They are not records (a record would repeat another record with a different row; both readers\' pointer records carry no text of their own).')
w('')
w('| contract line | cell | points at |'); w('| --- | --- | --- |')
for (ln, pf, what) in [(416, 'P1', 'as D13 (Pass 1 of the D13 row)'), (416, 'F1', 'the last Fail of D13 (1 and 2 swapped)'), (428, 'P1', 'as D5'), (432, 'P1', 'as D2, counts'),
                       (436, 'P1', 'as D4'), (439, 'P1', 'as D9'), (440, 'P1', 'as D5'), (442, 'P1', 'as D10'), (462, 'P1', 'as D8 (a split_by investigation)'),
                       (467, 'P1', 'as D16, order'), (468, 'P1', 'as D16, order')]:
    w(f'| {ln} | {pf} | {what} |')
w('')
w('Also without a record: the two "see the rows" cells of the D2 row (line 379), and the two D17 cells (line 454: "a renderer test: a report text that holds every printed blocker line" and "the same text without the `reversal` line"), which are report texts for a renderer test, not typed sentences. Total: 183 Pass or Fail items = 168 records + 11 pointer + 2 "see the rows" + 2 D17.')
w('')
w('## 6. Counts, against contract line 30')
w('')
w('Line 30: "165 sentences run, in 58 rows of section 8; the tables print 169 cells: four repeat another row\'s cell, one is a report text, and one example, the D8 Pass on a `within` series, is run but printed only by its W0 twin".')
w('')
n_rec = len(E); n_print = sum(1 for r in E if r['cell'] is not None); n_rep = sum(1 for r in E if r['repeat_of'] is not None); n_run = n_rec - n_rep
w('| | contract | here |'); w('| --- | --- | --- |')
w('| rows of section 8 | 58 | 58 (run: `extract.py`; both readers 58) |')
w(f'| printed sentence cells (records with a cell) | | {n_print} |')
w('| printed text cells (sentence cells + 2 D17 report texts) | 169 | 170 |')
w('| repeats of another row\'s cell | 4 | 5 |')
w(f'| records | | {n_rec} (168 printed + 1 not printed) |')
w(f'| run sentences (`repeat_of` null) | 165 | {n_run} |')
w('')
w('The contract numbers are reproduced by one reading and not by the other: if the contract counts the four repeats of the quantifier and D18 cells (Quantifier F2 = D10-reversal F1, Quantifier F3 = D10-reversal F2, D18 P1 = Premise-agreement P1, D18 F1 = Premise-agreement F1) and not the fifth (D15 P1 = D8 P1, the sentence "Fewer new iOS players is one hypothesis for the iOS fall of -12.07%." with the same fields and cites), and counts the D17 pair as one report text, then 163 + 5 sentence cells + 1 = 169 cells and 163 + 1 (D15 P1 counted as its own) + 1 hidden = 165 run. With every textual repeat marked, as here, 163 + 1 hidden = 164 run and 170 text cells. I mark all five: D15 P1 is the same sentence with the same typed fields and cites as D8 P1 (run: A and B agree, my own comparison of text and fields agrees). To run 165, a harness would run D15 P1 as well (set its `repeat_of` to null). Listed in open issues and in the differences from the contract.')
w('')
w('Per contract section (records, Pass, Fail), run by `examples.check.py` (`examples.check.out`).')
w('')
w('## 7. Anchor check')
w('')
w('The first four records of `sandbox/analyst-iv-diagnose/tests/data/rules/evidence.json` against the first four of `examples.json` on the 20 keys (cites and `others` as full strings): no difference (run). Fail 1 `D1 cites nothing`, record 3 the Pass text eight times (439 characters) `D1 text over the cap`, record 4 `D1c`. An earlier draft of mine held `others` of the D1c records in notation; that was my slip and is fixed (`others` is the full-string list).')
w('')

w('## 8. Open issues (contract ambiguities and inconsistencies, with my reading)')
w('')
OPEN = json.load(open('open_issues.json'))
for n, t in enumerate(OPEN, 1):
    w(f'{n}. {t}')
w('')
open(G + 'reconcile.md', 'w').write('\n'.join(out) + '\n')
print(len(out), 'lines')
