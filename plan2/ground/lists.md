# lists: the word lists, the battery and the each-form data, rebuilt from the committed contract

Authority: contract revision 8, `docs/design/2026-12-02-analyst-iv-diagnose-contract.md` (626 lines), and the design beside it.
Nothing here is taken from the lost oracle. Every figure is read from the contract ("contract line N") or from a run
(the command is named). Files, all under `ground/oracle-reuse/data/`:

| File | What it is |
| --- | --- |
| `words.py` | every closed list of 7.4 and 8.4 as data, plus the two refusal lists outside 8.4 (D13 absence, D16 markers); `python words.py` prints the forms per class |
| `each_form_lists.json` | 492 records `{class, rule_id, problem_code, form, context, sentence, fields, cites, ...}` |
| `battery.json` | the 9 rows of 8.7 (contract lines 476 to 484) |
| `known_passes.json` | the 8 known passes of 8.8 and the pointer row `C14, A1` (lines 492 to 500) |
| `lists.check.py` | stdlib-only check of the four files; prints the counts |

Scratch (not deliverables): `ground/work-lists/` (`gen_data.py` writes the three JSON files; `cross84.py` re-parses the contract
and compares with `words.py`; `scan_pass.py`, `overlaps.py`, `isolation.py` are the scans behind the findings below; `tamper/` is the copy used to prove the check fails).

## 1. How each file was made

**words.py.** Typed by hand from lines 424 to 444 (8.4), line 419 (the 8.3 absence forms), line 464 (the 8.6 markers),
the 7.4 lists and the section-6 check short names. Then verified with `work-lists/cross84.py`, which parses the contract text
independently (the 8.4 table cells, the Range row's comparative list, the absence and marker lists, the 7.4 lists, the section-6 names,
the 9.1 `read_source` column) and compares each with `words.py`: `ALL OK`, 102 comparisons. The 9.1 `read_source` union equals the 7.4 list.
Lemma tables (Causal 30 lemmas, Closed world 37 lemmas in 6 cause-kind classes) are dicts lemma -> forms.

**each_form_lists.json, battery.json, known_passes.json.** `work-lists/gen_data.py` imports `words.py`, reads every contract sentence
(the Fail examples, the 8.7 sentences, the 8.8 sentences, the D16 Pass 1) from the contract file by line number (so there is no typo in a
verbatim sentence), expands the shorthand groups of section 1 (EVC, PA, INST, F4C, LAG, PIL) and renders one sentence per form.

**lists.check.py** loads the four files and asserts: no empty class; no duplicate form within a class; every rule id of the battery
and of the each-form records is one of D1 to D19 (contract line 7); the form total equals the reported number (492, with the 8.4/8.3/8.6 split 452/8/32);
each-form forms equal `words.py` class by class; the battery and known-pass tags are the ones the contract has. Run: `python -I lists.check.py` prints `OK`.
Proof that it fails when it should (copy in `work-lists/tamper/`): a battery rule id `D99`, a duplicated record, a duplicated form in `words.py`, and one dropped form each stop it with an `AssertionError`.

## 2. How a form is counted

A form is one comma-separated item of a list of the contract. A multi-word item is one form. `driven by` is a form of its own beside `driven`
(the drive lemma has 6 forms: drive, drives, driven, drove, driving, driven by). Every form of every lemma counts. A form that two classes list counts in each.
The lemma tables are counted after the lemma is spelled out, never by lemma.

### Why 487 (and not 492)

The figure 487 is not in contract section 1 (`grep 487` on the contract gives no match). It is in design line 200 ("the each-form test with its 487 forms").
The partition that gives it (old task notes `work-state/notes/T20.txt`, `T21.txt`, `T29.txt`, `T30.txt`, `T32.txt`, `T36.txt` state the running total, which I matched class by class):

    452  forms of the explicit refusal lists of 8.4 (all classes, the five coincidence words included)
    - 5  coincidence words (not in the old count)
    + 8  D13 absence forms (8.3, contract line 419)
    +32  D16 free-text markers (8.6, contract line 464)
    = 487

The file has 492 records because it keeps the five coincidence words (`coincides with, coincide with, is consistent with, is one of, precedes`, line 439).
They are listed in the Share and coincidence row, so the 8.4 sentence "each form of every refusal list of this section" (line 424) includes them; the old count did not.
Dropping `class == coincidence` gives exactly 487 (`lists.check.py` asserts it). Both numbers are reported.

## 3. Counts per class

| class (words.py constant) | forms | rule, problem code | contract |
| --- | ---: | --- | --- |
| causal (CAUSAL, 30 lemmas) | 97 | D14 causal | 8.4 line 428 |
| confidence | 15 | D14 confidence | 429 |
| quantifier | 39 | D6 quantifier | 430 |
| counterfactual | 6 | D6 counterfactual | 431 |
| equivalence | 25 | D6 equivalence | 432 |
| noise | 19 | D8 noise word | 433 |
| noise_unusual (`unusual, unusually`) | 2 | D8 unusual at n=4 | 433 |
| range_comparative | 35 | D8 comparative | 434 |
| time_after (the first five) | 5 | D6 time word | 435 |
| time_when (the second five) | 5 | D6 time word | 435 |
| forecast | 9 | D6 forecast | 436 |
| verdict | 14 | D14 verdict word | 437 |
| refutation | 22 | D14 verdict word | 437 |
| fit | 6 | D15 fit word | 437 |
| share | 7 | D9 share word in kind describes | 439 |
| coincidence | 5 | D13 frame (judgment) | 439 |
| singling_out | 8 | D13 singling-out word | 440 |
| closed_world (CLOSED_WORLD, 37 lemmas, 6 classes) | 95 | D12 cause word | 441 |
| mix_rate | 11 | D10 refused phrase | 442 |
| retention_refused | 15 | D19 retention word | 443 |
| retention_hypothesis_only (`cohort quality, the release hit everyone`) | 2 | D19 retention word | 443 |
| premise_disagree | 6 | D18 disagree word against yes | 444 |
| premise_agree | 4 | D18 agree or disagree words | 444 |
| **8.4 subtotal** | **452** | | |
| absence (D13) | 8 | D13 absence form | 8.3 line 419 |
| free_text_marker (D16) | 32 | D16 free text | 8.6 line 464 |
| **each_form_lists.json** | **492** | | 452 + 8 + 32 |

Closed-world forms per cause-kind class: release_content 15, acquisition 3, campaign 6, holiday 3, instrumentation 7, other_external 3 (sum 37 lemmas' forms = 95 after
the two table header items are dropped; the raw items counted 97).

Other lists transcribed in `words.py` but **not** in the each-form file (counts):
Direction up 10 and down 11 (an agreement rule, D6, not a refusal list); the three forms "allowed with the interval entries cited" in the Retention row (3);
the loose range forms of the Range row (16, my expansion of the prose, see 5.4); the 7 check short names (allowed exceptions of the closed-world rule);
7.4: `read_source` 9, `instrumentation_audit` 3, `share_percent` 3, `duration_weeks` 3, `within_days` 3, event kinds 7; the registered phrases (14) and event nouns (8) of line 424.

Battery: 9 rows (7 refused, 2 allowed). Known passes: 8 sentences plus the pointer row `C14, A1`; 11 further wordings named as passing in the "Why it passes" cells
(`also ...`: PT6 1, RG13 3, EQ13 2, AB1 3, FT6 2).

## 4. The context of each record

`context` is a frame with `{form}` (or `{Form}` for a sentence-initial slot). `sentence` is the frame filled. The record also holds `fields_text` and `fields`
(section, kind, segment, event, cause kind, predicts, check, action, fixture, in the notation of section 1), `cites_text` (shorthand kept) and `cites` (expanded),
`fixture`, `example` and `example_line` (the contract's own Fail sentence of the row, verbatim), `basis` and `note`.
`basis` says how the frame was made: `fail example, form slotted` (the contract's Fail with the listed word replaced), `edited` (the Fail held a second listed word,
which I replaced so that the form under test is alone in the sentence), or `judgment` (the contract gives no sentence for the class).
`lists.md` section 6 names the judgments. `work-lists/isolation.py` scans every sentence for other listed words:
no sentence holds a second form of its own class that is not a containment, and the hits of other classes are those of section 5 below.

## 5. Contradictions and observations in the contract's lists

Numbers are contract lines. "Reading" is what I did.

1. **The each-form sentence says "refusal list of this section" (line 424), but the 487 includes lists of 8.3 and 8.6.** The D13 absence forms (line 419, 8)
   and the D16 markers (line 464, 32) are in the count, and the five coincidence words (line 439) are not. Reading: all three kinds are in the file, tagged by `section`, and both totals are reported (492 / 487).
2. **`(8.7)` in line 424** ("is refused in the context its row names (8.7)") does not say what a "context" is. Reading: the row's own Fail sentence with its field notation (section, kind, segment, event, cites), as 8.7 writes contexts.
3. **`agrees with` is a fit word (line 437) and a verbatim part of three Pass sentences** (lines 389, 444, 455: "which agrees with the brief's 8% at its rounding", "agrees with the computed -7.99%").
   The exceptions of the row name only `is consistent with` (kind coincides) and bare `matches` and `agrees` (premise agreement). Premise agreement (line 444) lists `agrees`, not `agrees with`.
   Reading: the premise exception covers `agrees with` by containment of `agrees`; the contract should say so.
4. **The D19 words "allowed with the interval entries cited" contain Noise-list words** (line 443: `distinguishable from sampling noise`, `not distinguishable from sampling noise`, `binomial noise only`
   hold `noise` of line 433; `binomial noise only` also holds `only` of the Singling-out row, line 440). They are not in the registered phrases (line 424), and the Noise row has no exception for them.
   The D19 Pass sentence of line 443 therefore breaks the Noise list as worded. Reading: a registered phrase is missing from line 424.
5. **The D13 absence form `none of the listed` (line 419) contains the Quantifier form `none of` (line 430, refused in every sentence, no exception).**
   Its "refused unless the sentence cites `candidates.n_on_onset_day` and it reads 0" is then vacuous for that form. Reading: as worded, `none of the listed` is refused even when allowed by 8.3; the each-form record for it has the 8.3 context and is also hit by the Quantifier list.
6. **A form in two lists.** `is consistent with` is in Fit (line 437, "allowed in kind coincides") and in Share and coincidence (line 439, "only in the frames of D13"); `matches` in Fit and in Premise agree (line 444);
   `higher` and `lower` in Range comparatives (line 434) and in Direction (line 438); `largest` and `biggest` in Quantifier (line 430) and in the loose range forms (line 434).
   `bigger`, `further`, `greater` are in both the comparatives and the loose-form prose of the Range row. No form is written twice within a list (`overlaps.py`: no within-class duplicate; 523 distinct strings over all classes).
7. **Coincidence words and the D13 frames.** `coincides with`, `coincide with` and `is consistent with` appear in no frame F1 to F6 of D13 (line 414 and following); only `precedes` (F3) and `is one of` (F4) do.
   The Verdict row says `is consistent with` is allowed in kind coincides, and the Share row says coincidence words stand only in the frames of D13. The contract names no problem code for them
   (the row's Fail is a share word with `D9 share word in kind describes`). Reading: code `D13 frame`, marked `judgment` in `problem_code_basis`.
8. **A class named in a row but not defined.** The "17 of them" of line 472 ("blame, equivalence, counterfactual and range claims in other words: 17 of them") are listed nowhere in the contract;
   the design (line 157) says "dropping any of those 17 words". They are the checker sentences each covered by one word of an 8.4 list. Not reproducible from the committed text.
   Also: the design says 8.8 lists "8 classes" (line 212); 8.8 has 8 tagged rows and a ninth pointer row (`C14, A1`, which is battery, not a class).
9. **Event nouns (line 424) against the event kinds of 7.4.** The nouns are release, campaign, incident, holiday, experiment, ramp, definition change, tracking change (8); the kinds are 7 (`experiment_ramp` is one kind).
   `incident`, `experiment` and `ramp` are lemmas of no closed-world table (line 441); `bots` and `tracking change` are closed-world forms and also Equivalence forms (`no bots`, `no tracking change`, line 432).
10. **Direction word without a figure in a known pass.** FT6 (line 499, "Revert iOS 3.4 on iOS to get the lost players back") contains `lost` (Direction down, line 438). With no figure after it,
    the rule needs "the sign of the declared segment's change entry, which must then be cited", and PIL holds `installs.change_pct` only. The known passes have no Cites column, so which cites make FT6 pass is open.
11. **Battery T1 is also refused by D12** (the text `shipped`; the declared event's text does not hold `ship`), so the line 472 claim "no word list replaces the shape" holds only roughly. The asserted code is `D13 frame`.
12. **Lemma tables that are not fully inflected although line 424 says "every form written out".** `involve` has only `involved in`, `owe` only `owing to`, `effect` has no plural,
    `build`/`builds` have no `built` or `building` (line 441), `logging` stands alone. Not a contradiction; each form is counted as written.
13. **Forms that contain a shorter form of their own list or of the free-text markers**, so that a test of the longer form cannot tell the two apart (`overlaps.py`, 44 containment pairs over all lists, among them):
    `driven by`/`driven`, `because of`/`because`, `explained by`/`explained`, `does not fit`/`fit`, `pure rate change`/`pure`, `pure mix`/`pure`, `so that`/`that`;
    `the culprit` (marker) holds `culprit` (Causal); `every earlier` holds `every` (Quantifier); five Causal forms `is behind` ... `being behind` hold the marker `behind`
    (the markers act only in a D16 first clause); `lost for good` and `gone for good` hold the Quantifier form `good`; `no bots` and `no tracking change` hold closed-world forms;
    `the release hit everyone` holds the closed-world form `release`; `only in the mix` holds `only`.
14. **Time words.** The first five (`after, following, since, ...`) are refused in kinds coincides, hypothesis, acts and elsewhere only without an ISO date (line 435), so the each-form context (kind `describes`, no ISO date) is a choice of which context to test.
15. **Retention frame.** The class is refused "in sentences about the retention or the players' metric" (line 443); the frame `5,589 {form} between 2026-11-22 and 2026-11-29.` (cites `window.dates`, `lifecycle.churned[players]`)
    is the row's Fail with `players left the game` cut to the slot, so that single words (`final`, `settled`, `locked`, `hazard`) are tested alone. Judgment: whether a bare adjective is refused in that frame is the verifier's to decide.

## 6. Where a parse was a judgment

1. **Problem code.** The Fail cell ends with the id of the row plus a tag ("D14 causal", "D6 quantifier"). Whether a test asserts the id alone or id plus tag is not stated.
   Every record carries `rule_id` (id alone) and `problem_code` (id plus tag as the contract writes it). Where a class has no tag of its own, I took the row's Fail tag:
   `D8 noise word` for the 19 noise words is the tag of line 389's use; the row's only Fail (line 433) is `D8 unusual at n=4`, used for `unusual, unusually`.
   The five coincidence words carry `D13 frame` (judgment, flagged `problem_code_basis`).
2. **Frames for classes whose row has one Fail sentence for many words.** The frame is the row's Fail with the form slotted; where the Fail held two listed words I replaced one (basis `edited`) so a form is tested alone:
   Counterfactual (line 431: `Without`, `would`, `6% higher`), Range comparatives (line 434: `steeper`, `than`), Time words (line 435), Forecast (line 436), Closed world (line 441: `build`, `shipped`),
   Retention refused (line 443: `players left`, `left the game`; the frame drops the word `players` so no frame word is a form), Premise agree (line 455 shortened).
   Quantifier forms ending in `of` (`all of`, `none of`, ...) take `{Form} the fall is in iOS.`; `both` takes its own frame (line 430's Fail).
3. **Noise words.** The 19 use the frame of the row's only Fail ("larger than all 4 earlier changes ... is {form}: the smallest p this check can give is 0.2000.", fixture `short`, line 433).
   Since a sentence citing a `range` entry also refuses comparatives (line 434), that frame holds `larger`, `than`, `smallest`; the Noise class is refused beside them, so a test cannot isolate it (`isolation.py` lists the pairs).
4. **Loose range forms (16).** Line 434 says "Every loose form is detected (`greater`, `bigger`, `further`, `more extreme than all or any earlier changes`; `usual`, `normal` or `typical range`, `variation`, `band`;
   `outside`, `inside` or `within the range`; `largest`, `biggest`, `smallest ... in the history`)". I expanded it into `RANGE_LOOSE` (16 strings, see `words.py`). Judgment, not in the each-form file.
5. **Retention "in kind `hypothesis` only"** (2 forms): the contract gives no sentence; the frame is the D15 Pass 3 (ratio) shape with the form as subject (line 461), basis `judgment`.
6. **Battery and known passes: `; ...`** (FT2, A1, FT6). Read as "goes on with the frames of the D16 free-text Pass" (line 472): the expansion is the text of D16 Pass 1 after its first clause (line 464), in `text_expanded`,
   505, 485 and 468 characters, within the 650 the contract allows. The unexpanded text is kept in `text`.
7. **Cites and fields for the known passes.** 8.8 has no Cites column, so `cites` is `null` with a note; `fields` come from the parenthesis of the sentence cell (`(where, iOS)` and so on) and the row tag.
   The `also ...` fragments are kept as `also_pass` strings (not full sentences, no context).
8. **`expected`** is `refused` or `passes` (the contract writes `refused: D13 frame` or `allowed`); the contract's text is kept in `expected_text`.
9. **Free-text markers** use the first clause "Roll back iOS 3.4 for iOS players {form} the iOS fall" (the contract's own Fail replaces `to undo`, line 464) and the D16 Pass 1 tail; the sentence is at most 650 characters.

## 7. Evidence

- `python -I words.py`: per-class counts as in section 3, `all classes above 532` (= 492 + direction 21 + retention-allowed 3 + range-loose 16), 7.4 counts, `causal lemmas 30 closed-world lemmas 37 closed-world classes 6`.
- `python -I work-lists/cross84.py`: `ALL OK` (102 comparisons) after two parser fixes to the scratch script (not to `words.py`).
- `python -I oracle-reuse/data/lists.check.py`: `total forms 492 (8.4: 452, 8.3 D13 absence: 8, 8.6 D16 markers: 32)`, `total less the 5 coincidence forms: 487`, `battery rows 9: refused 7, passes 2`, `OK`.
- Tamper runs of `lists.check.py` (four, section 1) each end in `AssertionError`; the untouched copy ends in `OK`.
- `scan_pass.py`: 79 quoted Pass sentences, battery "allowed" rows and known passes scanned with the refusal lists; 30 had a hit, all explained by a registered phrase, a quotation, an event or check name, a cause-kind exception or a D13 frame, except items 3, 4 and 10 above.

## 8. Not checked

- No sentence was run through a verifier (`verify_claims.py` is built in T18 and later), so that each form is refused in its frame is unverified. The frames are contract Fail sentences with a form slotted;
  the ones marked `edited` and `judgment` are the least certain, and so are the problem codes of the five coincidence words and the 19 noise words.
- The loose range expansion and the `; ...` expansions are my reading of prose.
- The old oracle was not available, so I cannot say whether its frames agreed with these.
