### Q. Which count of example sentences is the contract's own, {{examples_contract}} or {{examples_final}}?

Key: examples
Status: closed
Summary: The contract says {{examples_contract}} example sentences are run; its tables give {{examples_final}}, and the plan builds {{examples_final}}.
Answer: Count {{examples_final}}. The four statements of {{examples_contract}} in the committed files ({{examples_statements}}) are corrected in their next revision. No sentence is missing and none is added.
Why: The contract counts {{examples_sum_contract}}: its printed cells, less the {{repeats_contract}} that repeat another row's cell, less one report text, plus the one example that is run and printed only by its twin (the D8 Pass on a `within` series). Its tables of section 8 print {{cells_sentence}} sentence cells and the two report texts of D17, and {{repeats_tables}} of the sentence cells repeat the text, fields and cites of another cell, so they give {{examples_sum_tables}}. The two sums differ in one place, the fifth repeat: the first Pass of D15 prints the sentence of the first Pass of D8 again (`Fewer new iOS players is one hypothesis for the iOS fall of -12.07%.`), and the contract's line names four repeats. (The contract also counts the two report texts of D17 as one; that is one cell and one report text less, which cancel.) {{examples_contract}} is reached only by running that sentence twice, and the completeness test would guard a sentence that is already a row. Almost every record has a row of the same text and verdict in the rule data files (`tests/data/rules`); the exceptions that the plan knows: the D10 Pass and Fail sentence that ends `to 54.4%.` has rows that end `at D1.` (the contract's text names no age), and a D13 Fail sentence has no row of its own text (tests written in code try that rule).
Options:
Recommended:
Basis: planner
Meanwhile: The plan builds and states {{examples_final}} (T36 adds the last rows; T37 repeats the count and gives the sum) and says where it does that the contract's own count is {{examples_contract}}.
Affects: T36, T37
Source: build contract amendments on the counts and on T36 (counts of example sentences).

### Q. May a sentence say "K of M looks exceeded" without a range entry?

Key: looks
Status: open
Summary: Rule D19 lets the phrase stand on the looks entries alone; rule D8 asks for the range entry as well.
Why: The contract's rule D8 allows its range phrases, this one among them, only with the `range` entry of the declared series and window. Its own D19 Pass example says `distinguishable from sampling noise` and ends `3 of 7 looks exceeded`, and it cites `looks.k` and `looks.m` and no `range` entry. Both cannot hold for that phrase. The plan lets D19 win for this phrase alone: it stands when the sentence cites `looks.k` and `looks.m` of the declared series and K and M equal those two entries; with `looks.m` alone it is refused. D8 is unchanged for the other range phrases. In a sentence that cites a `looks` entry the word `look` or `looks` is read as well: it stands only inside this phrase, so `all 7 looks exceeded` and `3 of 7 looks did not exceed` are refused; the contract lists no loose form of the looks.
Example: The contract's D19 Pass sentence `The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).` passes under the plan's reading. If D8 wins, it is refused for want of a `range` entry, and the example has to change.
Options:
- D19 wins for this phrase (as built) :: The contract's D19 Pass example passes as written. One exception to D8 is written into the contract.
- D8 wins :: The phrase needs a range entry everywhere. The D19 Pass example can no longer pass as written, so one contract example changes or goes, the count of example sentences may move with it, and T36 changes `verify_claims.py` and its rows.
Recommended: D19 wins for this phrase (as built) :: One of the contract's own Pass examples depends on it, and the rule still ties K and M to the two entries that print them.
Basis: planner
Built: recommended
Meanwhile: T36 builds the D19 reading and the fix run for T33 to T37 tightens it (K and M must equal the cited entries, and the word `looks` stands only in the phrase); the contract is not edited.
Affects: T36
Source: build contract amendments on the review of T18 to T25, on T36 and on the fix run for T33 to T37.

### Q. Does the owner accept the readings of D5, D19 and D10 that the fix runs added?

Key: readings
Status: open
Summary: The {{gl_fix_run}} made the segment-name, retention and mix-and-rate rules stricter than the contract's text; each stricter reading is built and tested, and the options below name them.
Why: The contract states D5, D19 and D10 shortly. After the review of T33 to T37 the fix run turned each of items 1 to 7 of the following into code, with rule rows and mutations; the second fix run, for the critique of the whole plan, did the same for items 8 to 10 and widened the first. None of them is in the contract's text, so each is the plan's reading until the owner confirms it or the contract is revised.

1. The age a retention sentence writes. It writes the age it declares as `D<n>` and no other. Any case and any decimal digits are read, so writing it again is allowed and a lone `d1` is the age `D1`. `W<n>` and `Wk<n>` count as ages, so `d7`, `Wk1`, `W4`, `W0` or `W1` beside the declared `D1` is refused as "two ages" (item 10 on the labels of the windows), and one other age alone (`D7`, `Wk1`, `W1`) as "the age written is D7; the sentence declares D1". No age at all (`Next-day`, an age in words such as `seventh-day`) is refused as "writes no age"; an ISO week such as `2026-W47` is no age. The contract says only that the sentence writes one age.
2. Which sentence is a retention sentence. A sentence that cites a contrast entry is one, whatever metric it declares, and must cite the retention `definition` entry. Installs, relation and event entries do not make a retention sentence.
3. The installs statement. It is read slot by slot against the installs entries of the series (the percent with the sign of fell or rose, the days below or above the base week, the days of the window, the first day), not by its shape.
4. Provisional cells. `distinguishable from sampling noise`, and its negation, are refused when the retention cell of the cited interval is provisional or not yet observable; `binomial noise only` may still be printed with the interval.
5. Wording against the interval. `distinguishable` needs both ends of the cited Newcombe entries on one side of zero; `not distinguishable` needs an interval that holds zero; the interval entries must be those of the declared segment. A sentence that cites a retention or a contrast entry may write a word of the stem `distinguish` only inside those two phrases (`distinguishable from zero` is refused), reads `n't` as `not`, and refuses the phrase when `never`, `hardly`, `barely`, `scarcely`, `neither`, `without`, `cannot`, `no longer` or a second `not` stands in the three words before it.
6. The D10 text trigger. The mix-and-rate rules also fire when the sentence's own text holds `mix effect` or `rate effect` in any case, not only when it cites the split entries.
7. The looks slots. K must equal the `looks.k` entry and M the `looks.m` entry when they are cited, also inside the `distinguishable` sentence, and the word `look` or `looks` in a sentence that cites a looks entry stands only in `K of M looks exceeded`.
8. The D5 name case. Another segment's name is found in a sentence in any case when the value has four letters or more or a lower-case letter, and as written when it is short and in capitals (`US`, `ROW`); a value that equals its lower case (`free`) is a name only between back ticks. The contract's D5 says only `a value that is an ordinary word only inside backticks`, and before the second fix run a value that was not in lower case was found as written only. A segment value that is a capitalised everyday word (`Other`, `Web`, `Free`, `Paid`, `Organic`, `North`) therefore refuses that word in lower case in any sentence, whatever its segment, a sentence about the total included. With `platform=Other` added to the case's segments, `iOS fell 12.07% while the other platforms rose.` is refused as "D5 text names a segment that is not the declared one", and so are `organic growth`, `a free-to-play market`, `paid users`, `in the north` and `the web` in sentences about iOS beside the values `Organic`, `Free`, `Paid`, `North` and `Web`; each passes without its value. A lower-case value `tier=free` passes `among free players` and refuses it between back ticks. The case holds no such value, and how often a model writes such a word beside one is unmeasured until T38.
9. The D5 complement and the enumeration noun. The declared segment written as everything else is refused as "D5 text negates the declared segment": beside the declared `iOS`, `Non-iOS`, `not iOS` (so `not iOS-specific` and `not iOS alone` too), `excluding iOS`, `Everything but iOS` and `Everyone but iOS` are refused, and `Players outside iOS`, `Players not on iOS`, `excluding the first day` and `without the new tutorial` pass. In `S is the only <noun> that fell` the noun must be the dimension of the cited segments: with iOS and Android cited, `platforms`, `one`, `operating system` and `country` are refused as "D5 enumeration noun ... write `platform`", and `platform` and `Platform` pass. The contract's D5 rows say neither of the two; its enumeration example writes `platform`.
10. The labels of the windows as ages. The draft prompt names `W1` and `W0` as the values of the typed `windows` field, and item 1 reads them as ages, so a sentence that echoes a label in its prose is refused: `D1 retention of installs fell 2.08 pp in W1.` as "D19 two ages: the sentence writes D1, W1", and `in W1 against W0` likewise, naming `W0`, `D1` and `W1`. A model that does it costs a repair round (believed; the default is two repairs). Exempting exactly `W0` and `W1` is one change to the age pattern of `verify_binding.py` and one row (believed, not run); `W2`, `Wk1` and `w3` would stay ages. No example of the contract writes a label in prose.

The first reading also changes one of the contract's own examples: the D10 Pass sentence `The audience shifted toward Android: its share of installs rose from 38.3% to 54.4%.` declares D1 and now has to end "at D1.", as does the Fail beside it. The rule rows hold the changed sentence, so they match all but one of the exported example sentences by text until the contract is revised.
Example: The fourth reading in use. A sentence that calls the D7 change of a cohort that has not yet reached D7 `distinguishable from sampling noise` is refused; the same sentence with `binomial noise only` and the interval printed passes. Without that reading both pass. The eighth reading in use. A breakdown whose platform column holds a value `Other` makes `Daily active players fell 7.99%, and no other change is read.` refused as naming a segment that is not the declared one, although the sentence is about the total; with no such value the same sentence passes.
Options:
- Accept all and revise the contract (as built) :: The contract's D5, D19 and D10 rows, its word-list section and one example sentence are revised to say what the code does. Nothing in the plan changes.
- Accept those the owner names and take the contract's wording for the rest :: Each reading that is taken back is one rule edit in `verify_binding.py` (T22 for item 8 and item 9) or `verify_claims.py` of T36, with its rows and mutations; the count of example sentences may move.
- Take the D5 case rule back to as written for a Capitalised value, and accept the rest :: One edit in `_name` of `verify_binding.py` (T22): a value with a capital first letter and no other capital (`Other`, `Web`, `Free`, `Paid`, `Android`) is found as written only, and a value with an inner capital or all capitals of four letters or more (`iOS`, `macOS`, `EMEA`) in any case. Tried in a copy of the code, not built: `the other platforms`, `organic growth`, `a free-to-play market`, `in the north` and `the web` then pass beside the values `Other`, `Organic`, `Free`, `North` and `Web`, and so do `android` and `ANDROID` beside `Android`, a change of subject that the typed fields and the cites still bind (believed). The rows of the test of segment names in `tests/test_verify_binding.py` that write `android` and `ANDROID` change.
Recommended: Take the D5 case rule back to as written for a Capitalised value, and accept the rest :: Each of items 1 to 9 closes a way for a sentence to carry a figure or a verdict that its entries do not hold, and the review found each by trying it. Item 10 closes no such way: it costs a repair round when a model writes a label in prose, how often is unmeasured until the live run, and exempting `W0` and `W1` is then one change (believed, not run). The D5 case rule refuses everyday words (`other`, `web`, `free`) beside a value, a false refusal that costs a repair round, while a missed `android` is a change of subject that the typed fields and the cites still bind (believed). Neither rate is measured until the live run.
Basis: planner
Built: Accept all and revise the contract (as built)
Meanwhile: The plan builds all the readings above (T22, T34, T35 and T36, re-quoted by the fix runs); the contract is not edited.
Affects: T22, T34, T35, T36
Source: build contract amendment on the fix run for T33 to T37, items a to i; build contract amendment on the second fix run, items g and h; build notes, owner questions of those fix runs; the owner-question gather for this text, candidates on the D5 readings and the labels of the windows.

### Q. Are the D10 and D19 words that no code reads to be built?

Key: words
Status: open
Summary: `behaviour`, `within <segment>`, `install` and `cohort` appear in rules D10 and D19 and no check reads them.
Why: The contract's D10 row says that `behaviour` and `within S` cite the segment's `rate_term_pp`, and its D19 row says that a retention sentence holds `install` or `cohort`. The plan implements none of the four: no check reads them and no test refuses a sentence for them. The words are common in sentences that are right, so a refusal built before the live run would be a guess at the false-reject rate. The unbuilt words cost more than the example below shows. A retention sentence can rename the metric wholesale while it cites the definition of installs: all `10` variants tried (*retention of paying players*, *stickiness*, *engagement*, *measured on purchases*) passed, and the cheapest closed rule is that a sentence that declares a retention metric holds `install` once. The words that say which cohort grain, period and population a figure covers (*monthly cohorts*, *November against October*, *Q4*, *players*, *users*, *sessions*) are read by no check either, and D2 asks only that each date is held by some cited entry; the critique measured `14` of `19` grain and period phrasings and `19` of `21` population words passing, and a smaller re-try on the finished tree passed all of it. The cheapest closed rule is that when `retention` is written the metric name `D<n> retention of installs` stands verbatim.
Example: With `within S` built, a sentence that says a rate "within iOS" would have to cite iOS's `rate_term_pp` or be refused. Today it passes whether it cites it or not. In the same way `D1 retention of paying players fell 2.08 pp between the two windows.` passes the checks of the retention rows, with the cites of the installs figure that it renames.
Options:
- Leave them unbuilt and say so in the README (as built) :: No code. The live run shows from live sentences whether a model writes these words in a way worth refusing.
- Build them after the live run :: One new task after T38: each word with its rows and forms, sized after the measured drop rates.
- Build them now :: T36 grows by four rules and their rows and forms, and the false-reject rate of the new rules is as unmeasured as that of the old ones.
Recommended: Build them after the live run :: The live run is the first way to measure what a refusal costs; the four rules would be built on a guess. It costs one more task after T38, outside this plan, and until then a sentence that breaks one of the four words passes.
Basis: planner
Built: Leave them unbuilt and say so in the README (as built)
Meanwhile: T36 builds without them and says so under its limits.
Affects: T36, T38
Source: build contract amendment on T36, item h.

### Q. Do the lifecycle words stay free in a sentence that cites retention only?

Key: lifecycle_words
Status: open
Summary: The contract refuses the lifecycle words in sentences about retention; the plan refuses them only beside a lifecycle entry.
Why: The contract's D19 row refuses `hazard`, `survival`, `churn faster`, `lifetime`, `left the game`, `players left`, `quit`, `lost for good`, `gone for good`, `abandoned`, `individual players`, `individual users`, `final`, `settled` and `locked` in "sentences about the retention or the players' metric". T32 reads them only in a sentence that cites a lifecycle entry, and T36 did not widen that. A finding of the review of T33 to T37 asked for the wider reading and was recorded as known and not changed. Run through the built checks, one sentence for each word, the narrow reading leaves the list inert in the commonest sentence about retention: {{lifecycle_passing}} of the {{lifecycle_listed}} words pass in a sentence that cites retention entries only. The two that do not, `lost for good` and `gone for good`, are refused by the quantifier word `good` (rule D6) and not by this rule. The word `churned` asks for the `late_arriving_data` check beside a lifecycle entry and asks for nothing in a retention sentence. And `individual players` is more than a causal word there: a cohort table holds no player identity, so a retention sentence that says it states something that no entry holds.
Example: `Survival at D1 fell by 2.08 pp in the current week.` cites retention entries and no lifecycle entry, and writes the change that its entry holds. It passes under the plan's reading and is refused if the words apply to every retention sentence. (Without the figure the sentence is refused already, for want of a figure that an entry holds: rule D2.)
Options:
- Keep the narrow reading (as built) :: A lifecycle word is refused only beside a lifecycle entry. No change.
- Apply the words to every sentence that cites retention or lifecycle entries :: One trigger of the word class changes in `verify_claims.py`, with its rows and forms.
Recommended: Apply the words to every sentence that cites retention or lifecycle entries :: This is what the contract says, and `survival` or `lifetime` over a D1 rate claims something that no entry holds. It costs one changed trigger in `verify_claims.py` with its rows and forms, and a sentence like the example is refused, which costs a repair round.
Basis: planner
Built: Keep the narrow reading (as built)
Meanwhile: The plan builds the narrow reading (T32, left as it was by T36).
Affects: T32, T36
Source: build contract amendments on T32, T36 (item h) and the fix run for T33 to T37 (item p).

### Q. Do the closed word lists stay closed?

Key: closed_lists
Status: open
Summary: The word lists are closed by design; the reviews found classes of wording that pass them, among them inflected and hedged forms of listed causal words.
Why: A sentence is refused for a word on a list; a sentence that says the same in other words passes. The contract lists its known passes; the reviews of the built code found more. Among them: distribution words other than `accounts for`, `is concentrated in` and `offsets` (mainly, primarily, chiefly, the bulk, makes up, represents, contributed); agree and disagree synonyms (accurate, supports, reflects, equals, mistaken, corroborates); fall verbs outside the list for a fall (shrank, slid, slipped, dipped, eased, sank, contracted) written against a rise; connectives and evaluation words (hence, therefore, concerning, dramatic, severe); synonyms of `distinguishable` (chance, sampling error, `excludes zero`, and a negation worded with a word that is not on the closed list of negators, such as `fails to be distinguishable`; `isn't distinguishable` and a denial with `never`, `hardly` or another listed negator are read); `only`, `just` and `exclusively` beside a mix or rate effect; and a hyphen inside `mix effect` (`mix-effect`, and a non-breaking hyphen, passed both the check of words and the check of binding when tried; a hidden character inside it is refused as `D14 hidden character`). One class is different in kind, because the contract says that every form of a list is written out (its causal and closed-world rows are lemma tables): inflected forms of a listed causal word that the built list does not write out (`culprits`, `effects of`, `impacts of`, `owes to`, `linked with`, `ties to`, `involves`, `driver`, `causal`, `causation`), and a hedge or other filler word inside a listed phrase, because a phrase is matched only as adjacent words (`it was due in part to`, `due partly to`, `thanks in part to`, `contributed in part to`, `stems in part from`). Of {{inflected_tried}} such sentences tried, all {{inflected_tried}} passed all six checks, where the {{inflected_listed}} listed forms that they stand for were all refused. Each passes because the list is closed. The critique of the whole plan found three more classes. The hole in the direction words is one-sided: of `14` phrasings that write a rise as a fall (*shrank*, *slid*, *dipped*, *a decline of*, *is worse*, *off by*) `13` passed against a positive change, where a fall written as a rise was refused in all `8` tried; the cheapest closed fix is to refuse the fall lemmas and their noun and adjective forms beside an unsigned figure that is cited against a positive change. No check reads a comparison basis or a calendar word beside a true figure (*year over year*, *in Q4*, *yesterday*, *all-time low*: all `8` tried passed, although `window.basis` can be cited); the cheapest closed fix is a small class of such words that needs a cited `window.basis` entry. And several of the classes above contradict a figure that the sentence prints and cites (*excludes zero* beside an interval that holds `0`, *includes zero* beside `-3.92` to `-0.24`, *so nothing changed in what players do* beside a cited rate effect, *just a mix effect*); the cheapest closed guard is to refuse `zero`, `sampling error` and `chance` in a sentence that cites the Newcombe entries, unless they stand in the registered phrase. Each extends a list of contract 8.4, which the each-form test copies from the committed contract, so it is the owner's list decision.
Example: "The fall is mainly in iOS." passes because `mainly` is not on the distribution list and no share is read. Adding the word refuses it, and also refuses a correct sentence that happens to use the word.
Options:
- Keep the lists closed and add the known classes to the contract's list of known passes (as built) :: No code. The owner reads the classes and knows what the checks do not catch.
- Keep the other lists closed, write out the inflections of the listed causal words and let the multiword causal phrases take up to two filler words :: Each inflection is a row of the forms data and an edit of the list, and the filler rule is an edit of how a phrase is matched; it refuses the sentences of the class above and also refuses an honest sentence in which the words of a phrase happen to meet with up to two words between them, at a rate that is unmeasured until the live run.
- Widen the lists now :: Each word or class is a row of the forms data and a rule edit, the three cheapest closed fixes above among them; every word that is added can refuse a correct sentence, and the rate at which it does is unmeasured until the live run.
Recommended: Keep the other lists closed, write out the inflections of the listed causal words and let the multiword causal phrases take up to two filler words :: The inflections are the forms that the contract's own rule asks for, so they are a gap of the lists against their definition and not a new class of words, and a causal word is the one class whose false pass is a claim about why; widen the other classes only with the words that the live run shows a model writing, since the false-reject rate is unmeasured and a refused sentence costs a repair round.
Basis: planner
Built: Keep the lists closed and add the known classes to the contract's list of known passes (as built)
Meanwhile: The plan builds the lists as they stand, so the inflected and hedged forms above, a rise written as a fall, the basis and calendar words and the phrases that contradict a printed figure pass until you decide, and the limits of T20 say so; the live run measures what the lists refuse.
Affects: T20, T36, T38
Source: build notes, known passes found by the review of T18 to T25; build contract amendments on that review and on the fix run for T33 to T37 (item g); the critique of the whole plan (inflected and hedged forms).

### Q. Is a fit's move floor decided on the printed percent or on the exact change?

Key: floor
Status: open
Summary: The installs fit decides the move floor on the printed percent; the new-players fit decides it on the exact counts.
Why: A fit of a rival cause says `fits` only when a series moved by at least the move floor. For installs (T35) the decision reads the printed `change_pct`, so a fall of `9.996` percent prints as `-10.00` and counts as at the floor. For new players (T32, after the review of T26 to T32) it reads the exact counts, so a fall that prints as `-10.00` but is `9.997` percent is `cannot_say`. The two rules differ only where printing rounds across the floor.
Example: Installs fell by `9.996` percent: the report prints `-10.00`, the fit reads `fits`. New players fell by `9.997` percent: the report prints `-10.00` and the fit reads `cannot_say`.
Options:
- Decide both on the printed percent :: What the reader sees is what decides; the new-players fit changes (T32) with its test, and a printed `-10.00` always fits.
- Decide both on the exact change :: The floor is a rule about the data and printing is its display; the installs fit changes (T35), and a printed `-10.00` can read `cannot_say`.
- Keep both as built :: No change; the two fits disagree only when a figure rounds across the floor.
Recommended: Decide both on the exact change :: One rule is easier to explain than two, and the review of T26 to T32 chose the exact change for the new-players fit. It costs a change of the installs fit (T35) with its test, and a printed `-10.00` can then read `cannot_say`.
Basis: planner
Built: Keep both as built
Meanwhile: The plan builds the installs fit on the printed percent (T35, which lists it under its limits) and the new-players fit on the exact counts (T32).
Affects: T32, T35
Source: build contract amendments on T35 (item d) and the fix run for T26 to T32 (item l).

### Q. What should a run do when the header names no retention ages and the file holds fewer than the default ages?

Key: ages
Status: open
Summary: The default ages are {{default_ages}}; a file that holds fewer is refused with a message that names the missing age.
Why: A header that declares no `retention.ages` means the ages {{default_ages}}. A retention file that held only some of them made the data check `parts_sum_to_total` fail on the absent rows of an age that the cohorts had reached and withhold the movement for a reason that the user could not find. T34 therefore refuses a header that declares an age of which the file holds no row, the default ages included, with a message that names the age and says to list the ages the file holds. The contract's parameter table does not say this.
Example: A retention file with rows for D1 and D7 only and a header with no `retention.ages` is refused with D30 named. Adding the header line `retention.ages: 1, 7` makes the run read the file.
Options:
- Refuse and name the age (as built) :: The analyst adds one header line. Nothing is read that the header did not say.
- Read the ages the file holds when the header declares none :: No refusal; the ages printed depend on the file, and the headline age (the first age) can change from one export to the next.
Recommended: Refuse and name the age (as built) :: The message says the fix in one line, and a run never reads an age that the header did not name.
Basis: planner
Built: recommended
Meanwhile: T34 builds the refusal; the contract is not edited.
Affects: T04, T34
Source: build contract amendment on T34 (item a); build notes, layer for T34.

### Q. Which limits do the readers keep: the segment values of a retention table, and what the Word reader leaves unread?

Key: reader_limits
Status: open
Summary: A retention table may hold at most {{segment_value_cap}} segment values; the Word reader reads text and tables only.
Why: First, the retention reader refuses a table whose segment columns hold more than {{segment_value_cap}} distinct values together (the `all` of a column not counted). It is one constant and not one for each column. It bounds the number of values: a table of thousands of values is refused within a few seconds, and with the cap taken out such a table had not been read after {{uncapped_minutes}} minutes. It does not bound the time of a run, which the door's size limit of {{door_limit}} for a file does: a file at that limit with {{segment_value_cap}} values over {{worst_days}} cohort days is accepted and takes about {{worst_seconds}} seconds and {{worst_gb}} GB. The cap assumes the smallest ledger (one age and two whole windows of cohorts), and the timings come from one machine with four cores. The contract names no such limit. Second, the Word reader refuses tracked changes and text marked hidden directly on a run or a paragraph mark (`w:vanish`, `w:specVanish`, `w:webHidden`), and does not read headers, footers, comments, equations or pictures; a figure that a brief keeps only in one of them is not read. Text hidden through a style, white or tiny text and the text of a text box inside a paragraph are not looked for and may be read. Its text part is capped at {{docx_part_cap}} bytes. It has been run on hand-built files only.

The following facts of the Word reader are not stated above. (a) Word is believed to mark the tab and the page-number runs of a table of contents that it writes `w:webHidden`, so a brief that holds one would be refused as hidden text (`has hidden text; show or delete it and save again`). This is from memory of the file format: a contents paragraph built to that shape was refused, but no brief written by Word was run. The Word files of the plan's tests are zips of the one part `word/document.xml`, written by hand, with plain paragraphs, a one-row table and pictures; none holds a contents field, a text box or a note, so nothing in the tests shows how Word writes a contents table. (b) The text of a text box inside a paragraph is read as part of that paragraph, and in a hand-built file shaped as Word is believed to write a box, with a `Choice` copy and a `Fallback` copy of the text, it is read twice: `Before. Box figure 9%Box figure 9% After.` The contract's section 2.1 (Brief row) and the design's line on the Word reader say that text boxes are not read; the plan's amendment on the Word reader says instead that the text of a text box inside a paragraph is not looked for and may be read, and the committed sentences are not edited: they stay as they are until the contract and the design are revised. (c) Footnotes and endnotes are not read: the reader opens `word/document.xml` only, and a brief whose footnote and endnote hold `Footnote figure 31%.` gave its one paragraph and nothing else.
Example: A retention export split by country and platform that holds more values than the cap is refused with a message of the form "its segment columns hold N distinct values (the most in `<column>`: M); the limit is {{segment_value_cap}} in all; group the small ones into one value of their column, so that its rows still add to the all row". The analyst groups the small countries into one value and runs again.
Options:
- Keep both limits as built :: No change. The report of a Word brief does not list the parts that were not read.
- Change the cap (the owner names the number) :: One constant; the time of a refusal and of the longest accepted run depend on the number of values, so a larger cap needs a measured time first.
- Make the Word reader refuse a file that holds a part it does not read :: One more check in `readers/docx.py` and its rows; a brief with a header or a logo is then refused too.
- Stop refusing `w:webHidden` only :: `webHidden` is taken out of the marks that `readers/docx.py` refuses (one entry), and its refusal row and the `webHidden` rows of the test of the switched-off marks go. These statements change in step: the README, the docstring of `readers/docx.py`, the limits of T02, the amendment on the Word reader, the not-verified item on the Word reader and the Why of this question. A table of contents is then read as brief paragraphs (believed), and text hidden in web view only is read.
- Do not read the text of a text box :: The function that gathers the words of a paragraph in `readers/docx.py` stops at a text box, so that the contract's `text boxes are not read` holds, with one row each for a box in the `Choice` copy and in the `Fallback` copy; the statements above that name the text box change with it. A figure kept only in a text box is then not read, and no line says so (believed).
Recommended: Keep both limits as built :: The cap keeps the refusal of a table with thousands of values to a few seconds and the door's limit bounds the longest accepted run at about {{worst_seconds}} seconds; refusing every brief that has a header or a picture would turn away ordinary briefs. One real Word brief with a contents table should be run before the owner decides: if Word's table is refused as hidden text, the option to take is `Stop refusing w:webHidden only`, and if it is read nothing changes. The live run is the way to learn whether the other limits bite.
Basis: planner
Built: recommended
Meanwhile: T33 builds the cap and T02 the Word reader as described; the README lists both limits.
Affects: T02, T33
Source: build contract amendments on the Word reader and on the fix run for T33 to T37 (item l); the owner-question gather for this text, candidate on the refusals of the Word reader.

### Q. Should a reader's error repeat the whole of a hostile cell?

Key: echo
Status: open
Summary: A reader's problem line prints the value of the cell it refuses, whatever its length.
Why: The readers refuse a bad cell with a message that holds the cell's value, whole. A file whose cell is very long therefore gives a message of that length in the terminal and in the Question of a stopped run. A reviewer of the built code asked for a cut; the finding was set aside because the contract asks for the whole cell in the message, so that the analyst can find it. Cutting the value changes the text of every reader's refusal. The length is bounded already, though not by a cut: the csv module refuses a field of more than {{echo_cell_chars}} characters, and a refusal lists a bounded number of problems, so a message holds at most {{echo_cells}} cells, about {{echo_mb}} MB, which a file of cells that long makes in about {{echo_seconds}} seconds. One message is not bounded: when a model's answer has the wrong structure, the run's refusal lists the key names of the answer as the model wrote them.
Example: A breakdown whose `value` cell holds a very long run of letters is refused as not a number, and the message holds all of them, up to {{echo_cell_chars}} characters; a longer cell is refused as a field that is too large, and the message holds none of it.
Options:
- Print the cell whole (as built) :: No change; the analyst sees exactly what was refused.
- Cut the value at a fixed length, with an ellipsis and the length :: One helper in `errors.py` called by each reader and one row in each reader's refusal tests; the message no longer holds the whole cell, and the contract's sentence changes.
Recommended: Print the cell whole (as built) :: The contract asks for it, and the cost is a long line in the terminal of an analyst whose file holds a cell of that kind.
Basis: planner
Built: recommended
Meanwhile: The readers (T02, T05, T26, T31, T33) print the cell whole.
Affects: T02, T05
Source: build contract amendment on the fix run for T33 to T37 (item p); build notes, review of T33 to T37.

### Q. Should a column or a value named `(other)`, `(total)` or `(crossed)` be refused?

Key: reserved
Status: open
Summary: A segment column or value with one of these names, or the total row written `(Total)`, is read as the report's own label.
Why: The report writes the folded rest of a split as `(other)`, the whole as `(total)` and a crossed split as `(crossed)`. The reader refuses only the structural column names, so a column or a value that is literally named one of these is not told apart, and the run says nothing: it ends with status `ok` and exit code `0`. The same holds for the letters of the name: with every `(total),(total)` row of the case's breakdown written `(Total),(Total)`, the run ends with status `ok`, the headline prints the levels `11377.4` and `10468.9` where the unedited case prints `5688.7` and `5234.4` (the percent, `-7.99`, is the same), a segment `(Total)` appears in the split tables, and the only sign is that two checks, parts sum to total and the players tie-out, read `not_checkable` with the reason `the breakdown has no (total) row`. A value named `(other)` in a dimension of more than ten values, where the report folds the smallest into `(other)`, collides with the folded rest: the ledger holds both under one location and the printed table loses a row (found in T12, not refused; with fewer values it prints correctly). A column named `(total)` loses its own block of the report: a line that begins `no segments:` stands in its place. A column named `(crossed)` has its rows merged into the table of crossed cells, so its own table (base, current, contribution, share, rank, residual) is not printed and the crossed cells lose their columns too (found in the review of T33 to T37, set aside). `breakdown.RESERVED` holds only the structural names.
Example: A breakdown in which one dimension has twelve values, one of them `(other)`, gives a report whose table of that dimension has one `(other)` row where there should be two. A breakdown whose country column is named `(crossed)` gives a report with no country table: its rows stand in the table of crossed cells.
Options:
- Leave it and say so under the limits (as built) :: No change; the case is unlikely and named.
- Refuse such a name at the door, also when it differs only in letter case :: One list of reserved names in the breakdown reader (T05), compared with letter case folded, and one refusal row; an analyst whose export uses one of these names, or `(Total)`, renames the value before the run.
Recommended: Refuse such a name at the door, also when it differs only in letter case :: A lost row, a lost block, a merged table or levels printed twice as large, with status ok, is worse than a refusal that says what to rename, and the fix is one list and one row. It costs one list in the breakdown reader (T05) and one refusal row, and an analyst whose export uses such a name renames the value before the run.
Basis: planner
Built: Leave it and say so under the limits (as built)
Meanwhile: The plan builds the readers without it (T05, T12) and lists it under the limits.
Affects: T05, T12
Source: build notes, T12 revision outcome and review of T33 to T37; build contract amendment on the fix run for T33 to T37 (item p); the owner-question gather for this text, candidate on the total row.

### Q. Must kind `acts` be tied to the action `product_action`?

Key: acts
Status: open
Summary: The contract gives the action `product_action` the kind `acts`; the checks enforce the tie in one direction only.
Why: The contract's table of actions gives `product_action` the kind `acts`. Rule D16 refuses a free-text `product_action` under any other kind (`free-text action is kind acts`), and a Fail row guards that. The other direction is not tied: a sentence of kind `acts` with a plain action (`provide_data` or `rerun_when_complete`) is accepted, with the tag `acts` on a sentence that is no product action, no notice and no wider allowance of words. One test (`test_an_acts_sentence_of_another_action_needs_no_notice`) builds its case from a `provide_data` sentence of kind `acts`. The report prints the free-text notice beside a sentence whose action is `product_action`, which follows rule D17, so the notice does not depend on the kind.
Options:
- Refuse the other mismatch :: One line in `verify_reasons.py` that refuses kind `acts` with any action but `product_action` as D16, one Fail row in `tests/data/rules/reasons.json`, and a change of the test above, which needs another way to build its case.
- Leave the kind and the action independent in that direction (as built) :: The notice is keyed on the action, so no unlabelled product action can print; a data request tagged `acts` carries a wrong tag and nothing more.
Recommended: Refuse the other mismatch :: The contract states the tie, and a model that writes `acts` over a data request is writing something the contract does not allow. It costs one line and one row, and the test named above needs another way to build its case.
Basis: planner
Built: Leave the kind and the action independent in that direction (as built)
Meanwhile: The plan keys the notice on the action (T28).
Affects: T16, T28
Source: build contract amendment on T28 (item c).

### Q. Is a marker refused in every clause of a free-text action, or in the first only?

Key: markers
Status: open
Summary: The plan refuses the {{act_markers}} relative and purpose markers of a free-text action in every clause; the contract names the first clause.
Why: Rule D16 refuses relative and purpose markers (`that`, `which`, `so that`, `in order to`, `to undo`, `to restore` and the rest of the list) in the action of a free-text product action. The contract's rule reads the first clause; the plan reads every clause, because a marker after the first clause carries the same claim. Every contract example still passes. The markers are looked for with the engine of the words check, so a hyphen, a line break, a no-break space or a look-alike letter does not hide one.
Options:
- Every clause (as built) :: Stricter than the contract; a model that writes a purpose after a semicolon is refused and repairs.
- First clause only :: Exactly the contract's text; a purpose or a relative claim can stand in a later clause.
Recommended: Every clause (as built) :: A later clause says the same thing that the first would, and no example of the contract is lost.
Basis: planner
Built: recommended
Meanwhile: T29 builds every clause; the fix run reads the markers with the claims engine.
Affects: T29
Source: build contract amendments on T29 (item b) and on the fix run for T26 to T32 (item g).

### Q. Which refusals does the players file get?

Key: players
Status: open
Summary: The reader refuses a second `first_seen` and an empty `player_id`, and the tie-out fails on a missing day; the contract lists none of the three.
Why: The contract's text on the players file gives the columns, ISO dates, one row for each player and active day, and no other column. First, the players reader refuses a `player_id` that has two different `first_seen` dates, naming the row of the later one. The flows read one date for each player, and a reader that kept the last would make `new`, `resurrected` and the identities depend on the order of the rows. Second, it refuses a row whose `player_id` is empty, or white space only, which it reads as empty: a row names a player. Third, the players tie-out against the breakdown fails when a day of the three windows has no row in the players file and the breakdown counts players in that period; a cell of zero needs no row (the fix run's addition). The first two refusals were run on small typed files and the tie-out rule was read in `quality.py`, not run again for this text.
Example: A players file that gives one player two `first_seen` dates is refused with a message of the form `<file>: row <n>, column first_seen: <value> is not <first>, the first_seen of <player_id> in an earlier row`. A row that starts with a comma, so that its id is empty, is refused as `players.csv: row 2, column player_id: (empty) is not a player id; a row names a player`.
Options:
- Keep all three refusals (as built) :: The contract's next revision lists the second `first_seen`, the empty id and the missing-day rule.
- Drop the refusal of a second `first_seen` and read the first date :: The flows depend on the order of the rows for a player with conflicting dates, silently.
- Fail the tie-out on every missing day, also when the breakdown cell is zero :: An export that omits quiet days must add them.
Recommended: Keep all three refusals (as built) :: A reader must not guess which date is right, a row that names no player has nothing to count, and a missing day with players in the breakdown is a real gap in the file.
Basis: planner
Built: recommended
Meanwhile: T31 builds the reader and T32 the tie-out as described.
Affects: T31, T32
Source: build contract amendments on T31 (item a), on the fix run for T26 to T32 (item j) and on the second fix run (item n); build notes, owner questions of that fix run.

### Q. Which refusals does the change-log reader get, and how is an event named?

Key: changelog
Status: open
Summary: The reader refuses a bar in a log text or scope, and an event's name is the text before its first colon.
Why: First, the reader reads each run of white space (a line break among it) in a `text` or `scope` cell as one space and refuses a cell that holds ` | `, the separator of the parts of an event's description line. The contract is silent on both. A bar with no spaces stays allowed and is escaped in tables. Second, the name of an event is the text before its first colon. A name that holds a colon with no space after it, or a time of day, is therefore the short name in every check, and a sentence that writes the long form is refused under D13.
Example: The log text `Maintenance 02:00-04:00 UTC: servers moved` has the name `Maintenance 02`. A sentence that writes `Maintenance 02:00-04:00 UTC` is refused; the analyst writes `Maintenance 02` or renames the event in the log.
Options:
- Accept both and list them in the contract (as built) :: The contract's section on the change log gets two sentences. Nothing else changes.
- Ask the log's writer to avoid the bar and the colon :: The two refusals stay; the README names them as input rules.
- Name the event by the text before the first colon that is followed by a space :: A time of day stays in the name; the name rule changes in `readers/changelog.py`, which every check calls, and the rows of T26 and T30 change.
Recommended: Accept both and list them in the contract (as built) :: One rule for the name is in the reader, the table and the verifiers; a second rule would need all of them to change together.
Basis: planner
Built: recommended
Meanwhile: T26 builds both; the fix run makes one function the rule for the name.
Affects: T26, T30
Source: build contract amendment on the fix run for T26 to T32 (items d and e); build notes, owner questions of that fix run.

### Q. How should the retention reader and the retention range treat what the contract does not list?

Key: retention_reader
Status: open
Summary: The reader refuses a count above its cohort, mixed cohort grains and a segment column with no `all` row; too short a history raises an error that T34 catches.
Why: First, the retention reader refuses, beyond the contract's list, a `retained` above its `cohort_size`, a table that mixes day cohorts with week cohorts, and one segment column that holds `all` in no row. The contract says only that the segment columns hold `all` for the total row. Every column that is not one of the fixed columns is read as a segment, so a percent, a rate or a note beside the segments would be one; the refusal stops it at the door, before the limit on the number of segment values. Its message names the column, says that it is not one of the fixed columns and holds `all` in no row, and tells the analyst to remove it if it is a percent, a rate or a note and to write `all` in the total rows if it is a segment. A segment whose total rows are written `All`, `ALL`, `Total` or blank counts as having no `all` and is refused with the same message. Second, the contract says that with too few observable windows the blocker `retention_no_history` is printed and the range is `cannot_be_judged`. The built range raises an error for fewer than two usable windows of seven cohort days; the caller (T34) catches the error and gives the movement the range of its own change alone, which reads `cannot_be_judged`, and the gate raises the blocker from that entry. No real retention export has been seen, so the cell rules are the plan's proposals, tried on the case's two tables and small typed tables.
Example: A retention export with a column `retention_pct` that holds `0.4` and no `all` in it is refused, and so is one whose total rows say `All` or `Total` in the `platform` column; both messages tell the analyst to write `all` in the total rows if the column is a segment.
Options:
- Accept the refusals and the error and revise the contract (as built) :: The contract's sections on the retention table and the retention range change.
- Return `cannot_be_judged` for fewer than two windows instead of raising :: One change in `cohorts.py` and its caller; no catch is needed.
Recommended: Return `cannot_be_judged` for fewer than two windows instead of raising :: The contract says the range is `cannot_be_judged`, an export that is too short is a normal input, and an error that every caller must remember to catch is a trap. It costs one change in `cohorts.py` and one in its caller (T34).
Basis: planner
Built: Accept the refusals and the error and revise the contract (as built)
Meanwhile: T33 builds the error and T34 catches it.
Affects: T33, T34
Source: build contract amendments on T33 (items a and c) and on the second fix run (item n); build notes, owner questions of layer T33.

### Q. If the plan stops at the cut line, should the report list every rule as verified?

Key: cutline
Status: open
Summary: At the cut line `diagnosis.json` lists D1 to D19 as verified although D10, part of D13 and D19 have no code yet.
Why: `diagnosis.json` holds a `verification.rules` list, and the plan fills it with all of D1 to D19 from the first built version of the report. At the cut line ({{cut_task}}) the checks for D10, for the singling-out words and the absence form of D13 and for D19 are not built; T26 to T36 build them. The tool at the cut line is complete and useful, but its report says that more was checked than was. If the plan is built to the end the question does not arise.
Options:
- List D1 to D19 from the start (as built) :: No change; the report overstates until T36.
- List only the rules that have code, and add the rest as they are built :: One list in the report changes in T25 and again in T36; the cut-line report is honest.
Recommended: List only the rules that have code, and add the rest as they are built :: A report that says "verified" must be true of what it names, and the change is one list. It costs one list in the report that changes in T25 and again in T36; between the two the report names fewer rules.
Basis: planner
Built: List D1 to D19 from the start (as built)
Meanwhile: The plan builds the full list at the cut line (T25).
Affects: T25, T36
Source: build notes, review of T18 to T25 (not fixed, recorded); build contract amendment on that review (item d).

### Q. Is the smallest p printed half up everywhere?

Key: pmin
Status: withdrawn
Summary: Withdrawn: the gate lines print the smallest p as the entry holds it, so the two never differ.
Answer: The question assumed that the gate lines round the smallest p half to even and the ledger entry half up, so that an exact half such as `1/32` (after `31` earlier changes) prints `0.0312` in one and `0.0313` in the other. They do not differ, and nothing is built.
Why: The gate takes the smallest p from the text of the `range.p_min` entry and prints that text with its four decimals. A case of `33` weeks, whose smallest p is `1/32` and whose `n` is `31`, prints `0.0313` in the table and in the gate line.
Options:
Recommended:
Basis: planner
Meanwhile: The gate lines print the entry's text, as built.
Affects: T23, T35
Source: build contract amendment on the fix run for T33 to T37 (item j).

### Q. Are {{gate_seeds}} gate seeds kept in the suite?

Key: seeds
Status: open
Summary: The order rule of the product-action gate is tested on {{gate_seeds}} seeds of generated data; one seed would cost less time.
Why: The suite tests the order rule of the gate on {{gate_seeds}} seeds of the generated case: a product action with no earlier `read_source` of the acquisition sources is refused, and passes after one. The design's testing section and the contract's gate section ask for {{gate_seeds}} seeds, and they together take about {{seeds_seconds}} seconds. The review of T26 to T32 kept them for that reason. The project's rule is that a test earns its place; the second and third seed catch a fault only if the first happens to hide it.
Options:
- Keep {{gate_seeds}} seeds (as built) :: No change; the cost is the {{seeds_seconds}} seconds.
- Keep one seed :: The design and the contract are revised to say one; a fault that only some tables show can pass.
Recommended: Keep {{gate_seeds}} seeds (as built) :: They are what the design and the contract ask for, and the question is open only if the owner revises both.
Basis: recorded
Built: recommended
Meanwhile: T29 and T35 build the {{gate_seeds}} seeds.
Affects: T29, T35
Source: build notes, review of T26 to T32 (not fixed on purpose) and owner questions of its fix run.

### Q. Should a run check that `--out` can be written before the paid calls?

Key: out_check
Status: open
Summary: A folder that cannot be written is found only after the model has been called.
Why: The command writes `diagnosis.md` and `diagnosis.json` at the end. If the folder named by `--out` cannot be written, the run learns it after the premise and the draft have been paid for. The contract lists the cheap checks to make before a call; a writable output folder is not among them, and the command's docstring now says so.
Example: `analyst-iv-diagnose diagnose ... --out /readonly/report` runs both model calls and then exits with a message that the folder cannot be written.
Options:
- Leave it and keep the docstring's warning (as built) :: No change.
- Check the folder before the first call :: One function in the command and one row of its test; the check creates the folder, or tries a small file in it and removes it.
Recommended: Check the folder before the first call :: The check costs a file that is made and removed, and not checking costs a paid call that produces nothing. It costs one function in the command and one row of its test, and a small file made and removed in the folder.
Basis: planner
Built: Leave it and keep the docstring's warning (as built)
Meanwhile: T25 builds the command without the check.
Affects: T10, T25
Source: build notes, review of T18 to T25 (not fixed, recorded).

### Q. Is the ledger slice 2's own, or does it subclass the ledger of slice 1 on main?

Key: ledger
Status: default
Answer: Slice 2 owns its ledger. The design's section on the modules slice 2 newly owns lists `ledger.py` among them, and the owner's answers to the re-base ({{q_adapt}}) fix the imported names at {{imported_names}}; the plan took that reading and built no subclass. The owner may still ask for the subclass.
Summary: The plan builds its own ledger module; subclassing main's `Entry` and `Ledger` is the literal reading of "use main's ledger" and costs a tenth import.
Why: Slice 2 needs entries with a text, a file, a location, a withheld flag and a fact, and a builder that numbers them `E<n>`. Main's `Entry` has an id, a key, a label, a value, a unit, a source and a trust level, and its `Ledger` is mutable. A subclass would have to reach a private attribute, work around a closed `add`, give dummy values to `key` and `source`, and keep two row shapes. The plan therefore builds its own `ledger.py` and imports nothing from main's ledger. The alternative, subclassing, was built and its tests passed on its own files, but putting its files into a copy of the built tree gave {{swap_failed}} failing tests, and a full change needs more than those files: a public `entries` property, two names that `verify_evidence.py` imports, the list of allowed imports that the gate checks, the independence test, the collected counts and the README's import list. The owner's answer to the re-base allowed {{imported_names}} imported names; a subclass adds a tenth.
Options:
- Slice 2 owns its ledger (as built) :: Nothing changes; the imports stay at {{imported_names}} names, and the module is slice 2's to maintain.
- Subclass main's `Entry` and `Ledger` :: A tenth import and the changes above, then a re-run of the suite and of the mutation lists of the tasks that read the ledger; a change to main's ledger can then break slice 2.
Recommended: Slice 2 owns its ledger (as built) :: It keeps the owner's count of imported names, and nothing in slice 2 tests identity with main's `Entry`.
Basis: recorded
Built: recommended
Meanwhile: T02 builds the own ledger; T00 and T37 state the imported names.
Affects: T00, T02, T37
Source: re-base rules, decision on the ledger; owner's answer to the re-base.

### Q. How is the folded rest of a ratio dimension written?

Key: ratio_rest
Status: default
Summary: For a ratio metric the plan sums the rate terms of the folded segments into `(other)`, gives that row no rank and writes a `cuts` entry; the committed contract lists `cuts` for an additive dimension only.
Answer: The four defaults of the ratio split stand as built: the `(other)` row has the sum of the rate terms of the segments it folds, so that the rows add up to the rate effect; it has no rank; the whole of a ratio dimension has a `cuts` entry; the crossed cells of a ratio carry no cut.
Why: A ratio dimension has the top of an additive one: its ten largest segments by the size of the rate term, and the rest as one `<dimension>=(other)` row. The contract is silent on four points of that row, and the plan took a default for each (T12 builds them): the rate term of `(other)` is the sum of the terms of its rows, `(other)` has no rank, the whole of a ratio dimension has a `cuts` entry that the committed contract (section 3.4) lists for an additive dimension only and that the blocker `segments_outside_top` reads, and the crossed cells of a ratio write no cut.
Options:
- Keep the four defaults (as built) :: No change.
- The owner names the defaults to change :: T12 changes in the place each default names, with the rows of its tests and the tasks that read those entries.
Recommended: Keep the four defaults (as built) :: The sum keeps the rows of a split adding up to the rate effect that the split reports.
Basis: planner
Built: recommended
Meanwhile: T12 builds the four defaults; later tasks read them as built.
Affects: T12
Source: build notes, outcome of the revision of T12 (new defaults of the revision, which the owner may overturn).

### Q. Do the design and the contract stay in the repository until the live run is recorded?

Key: design_stay
Status: default
Summary: Design, contract and plan are deleted together in the commit that records the live run.
Answer: Keep them until the live run is recorded, then delete all three in one commit (git keeps them).
Why: Every task cites the contract by section, and the live run is described by the design. The design's own default deletes both at the merge of the built tasks, weeks before the live run, which would leave the plan pointing at files that no longer exist. A third order is open: the closing step of T38 deletes the documents once the README records the live run, which a bad result also does, while the follow-up tasks that a bad result calls for need the contract's example rows. Row nine of the design's section 16 (`Defaults taken`) also says that the table of the decisions made with the owner moves to the README; the plan does not carry it (the README of T37 holds no such table, and neither the front matter nor the README text of the plan promises one, searched for), so once the design is deleted those decisions ({{q_design_decisions}}) stay in git history only.
Options:
- Keep until the live run is recorded :: The built tasks may merge earlier; the repository carries three documents longer.
- Delete at the merge of the built tasks :: The plan stays but every contract reference in it is dead until the live run, and the live-run task must be read against the history.
- Delete after an acceptable recorded result, with the follow-up tasks done first :: The documents stay through every bad result and every follow-up task, so those tasks can use the contract's rows; the closing step of T38 waits for a result that the owner accepts, and the repository carries three documents for as long as that takes.
Recommended: Keep until the live run is recorded :: One rule governs all three documents, the plan's references stay valid, and committed code never cites them.
Basis: recorded
Built: recommended
Meanwhile: The plan assumes the first option; T37 and T38 say so, and the closing step of T38 makes the deletion once the README records the live run, whatever its result; T38 says that follow-up tasks are then written against the documents as git keeps them.
Affects: T37, T38
Source: planning record, user decision on the repository documents; owner decisions list.

### Q. In which order does an event's gate state name the reasons it is closed?

Key: gate_order
Status: default
Summary: The plan follows the contract's gate row, with "relations are computed for additive headlines" first.
Answer: The contract's gate row, with relations first.
Why: The contract's gate row and its own ratio fixture disagree on the order of the reasons, and the order decides what the report prints for ev3 (Halloween) on the two retention file sets. Neither choice changes any example verdict.
Example: With the contract's row, ev3 reads `closed: the campaign has no product test (9.1)` on file sets B and C and `closed at condition 4` on set A. With the example generator's order it reads `closed at condition 4: the event does not precede the onset within 14 days` on every set.
Options:
- The contract's gate row, with relations first :: ev3 reads as in the example above; one table of the same size as the other.
- The order of the example generator :: Relations, the data check, the cause kind, the numbered conditions, the campaign rule last; ev3 reads the second form on every file set.
Recommended: The contract's gate row, with relations first :: The contract text wins where the two disagree, and this reading departs from it by one move that its own fixture needs.
Basis: recorded
Built: recommended
Meanwhile: T28 builds the contract's row; T35 pins the six events on three file sets.
Affects: T28, T35
Source: planning record, user decision on the gate state; owner decisions list.

### Q. Do two gate texts keep the reference `(9.1)`?

Key: nine_one
Status: default
Summary: The two texts that print `(9.1)` are printed as the contract writes them, and lose the reference when the contract and the design are deleted.
Answer: Print both as the contract writes them; drop ` (9.1)` in the commit that deletes the contract and the design.
Why: The contract writes `closed: the cause kind <k> has no product test (9.1)` and `closed: the campaign has no product test (9.1)` and pins them in its own gate lines. `(9.1)` is contract 9.1, the section of the cause table, and a committed text may not cite a section number. Once the contract is deleted the reference points at nothing.
Options:
- Print both as the contract writes them, drop ` (9.1)` when the contract and the design are deleted :: The texts match the contract's fixtures until the live run is recorded; the closing step of T38 removes the reference from the two texts and from the tests of T28 and T35, one edit in the module that prints them and one in each test.
- Drop ` (9.1)` now :: No committed text cites a contract section at any time; the two texts and their tests differ from the contract's gate lines by those six characters (the space and `(9.1)`).
Recommended: Print both as the contract writes them, drop ` (9.1)` when the contract and the design are deleted :: The contract wins where a plan and it differ, and the change is one edit that T38 already makes.
Basis: recorded
Built: recommended
Meanwhile: T28 and T35 print the reference; the closing step of T38 removes it.
Affects: T28, T35, T38
Source: planning record, user decision on the two texts; build contract, defaults, first item.

### Q. Does a failed `partial_window` check also withhold the lifecycle?

Key: partial
Status: default
Summary: The code withholds the lifecycle of the current window too; the contract says "the `W1` entries" and its fixture lists no lifecycle.
Answer: Withhold the lifecycle of the current window too.
Why: The contract's table of data checks says that a failed `partial_window` withholds "the `W1` entries". The lifecycle has a `W1` transition that ends on the last day of the current window; when that day holds partial data, the counts of the transition are biased (churned too high; new, retained and resurrected too low). The contract's own fixture for the failure lists eight entry families (`movement`, `split`, `range`, `relation`, `candidates`, `installs`, `retention`, `contrast`) and no lifecycle; the built table (`quality.py`) holds a ninth, `funnel`, which the plan withholds with the others (a default listed under *Decisions made while planning*), but its case is a week-over-week mean of daily values, where no lifecycle is offered, so the fixture neither confirms nor excludes it. The review of T26 to T32 left the code as it is and the contract's text as it is.
Options:
- Withhold the lifecycle of the current window too :: The row of `partial_window` holds the nine entry families (the contract's eight and `funnel`) and `lifecycle`; the tests of T05 and T07 pin it; the contract's text is revised to list it.
- Withhold the nine entry families only :: The lifecycle of a partial last day stays citable, with the counts of that day short; the row and the lines of the tests of T05 and T07 that name the lifecycle change back.
Recommended: Withhold the lifecycle of the current window too :: The contract says the `W1` entries and defines the lifecycle's `W1` as a transition that ends on the partial day; reading its fixture of eight families as the whole rule would let a short day pass as churn.
Basis: recorded
Built: recommended
Meanwhile: T05 and T07 build the withholding; T11 and T32 read it.
Affects: T05, T07, T11, T32
Source: planning record, user decision on partial_window; build contract amendment on the fix run for T26 to T32 (items m and o).

### Q. What are the owner's decisions of the design's second section?

Key: design_decisions
Status: answered
Summary: The decisions that the owner took before the plan are in the design's second section; the plan builds them and changes none.
Answer: They stand as the design's second section states them. The plan builds them as they are: {{design_decisions}}.
Why: The design's second section is the record of what the owner decided in the rounds before the plan. Where a decision left room (for instance, which metric kinds the change log, the relations, the contrast and the gate apply to), the design reads it and the contract follows.
Options:
Recommended:
Basis: recorded
Meanwhile: The plan builds them as the design and the contract state them.
Affects:
Source: design, section on decisions already made with the owner.

### Q. How does slice 2 build on slice 1 as it stands on main?

Key: adapt
Status: answered
Summary: Slice 2 imports {{imported_names}} names from slice 1, builds the modules that main lacks itself, and takes main's replay file format.
Answer: Adapt. Slice 2 imports exactly the names the contract lists and no others, builds whatever main lacks inside slice 2, reads the replay file in main's format (one object holding a list for each stage), and quotes a file that is derived from slice 1's plan tree whole, with an origin header.
Why: Slice 1 on main is lighter than the slice 1 that the design was written against. The owner chose to adapt to it and not to bring the larger tree across.
Options:
Recommended:
Basis: recorded
Meanwhile: T02, T04 and T09 build the modules that main lacks; the amendments of this plan record each change.
Affects: T00, T02, T04, T09
Source: owner decisions list, re-base decisions.

### Q. Do the {{defaults_n}} defaults of the plan stand?

Key: defaults
Status: answered
Summary: The defaults taken where the contract and the design are silent stand as the plan states them.
Answer: The defaults stand as written. Two of them, the `(9.1)` texts and the words of the gate, may still be changed by the owner, as {{q_nine_one}} and {{q_gate_order}} say.
Why: The contract and the design are silent on {{defaults_n}} points, among them the text of every blocker, the layout of the two output files and the words of entries; the plan takes a default for each and pins each by one expected string, so a change is one edit and one visible test change. They are listed under [*Decisions made while planning*](#decisions-made-while-planning).
Options:
Recommended:
Basis: recorded
Meanwhile: The plan builds them.
Affects:
Source: owner decisions list.

### Q. Who runs the live run, and with what?

Key: live_run
Status: answered
Summary: The live run is made by hand on the owner's machine, with the owner's key and a spend limit set in the provider's console.
Answer: The owner, or an engineer beside the owner, types the commands of the live-run task by hand in a shell on the owner's own machine. The key is in the environment of that shell and in no file, and the spend limit is set in the provider's console before the first call. No key is given to an agent on a hosted machine.
Why: This environment has no key and no network, so no model has been called. The run measures what offline tests cannot: how often the word classes drop a sentence that a person would keep, and whether the model's drafts parse against the closed sets.
Options:
Recommended:
Basis: recorded
Meanwhile: The live-run task is a manual task; nothing in it is replayed.
Affects: T38
Source: owner decisions list.

### Q. Should advice written outside a free-text action (revert, roll back, should) be refused?

Key: adv
Status: open
Summary: Product advice worded as an observation passes every check, because the product-action gate keys on the typed action field.
Why: As built, a sentence such as `Daily active players fell 7.99%; revert the last app change.` passes in `what_moved`, and in a recommendation whose action is `monitor` or `provide_data`; so does `Split the change by platform: iOS fell 12.07%; switch off the welcome screens for new iOS players.` in a `split_by` investigation, because once a sentence begins with the frame that D16 asks of an investigation, the advice after the colon is not read as advice: the bare `Switch off the welcome screens for new iOS players.` is refused as `D16 investigation shape`, and the framed sentence passes with that advice or with `revert the last app change` after the semicolon (tried on the case). The range gate, the declared-event gate, the seven conditions, the markers and the printed notice "free text, read it" all key on the typed action, so none of them applies. In a test of the checker, `39` of `66` advice sentences worded as an observation passed every check. Design 2 row 12 kept the gate as designed; this is the way round it.
Example: The sentence `Daily active players fell 7.99%; revert the last app change.` stands in `what_moved` with its figure checked and its cite checked, and the report says nothing about a product action, though a reader will take the second clause as one.
Options:
- Accept as a known pass (as built) :: Nothing is built. The class is listed with its examples under what is not verified, and the design's owner may add it to contract 8.8. A reader has to take every sentence as possible advice; the gate protects less than design 15 already says.
- Refuse a closed list of advice words outside a free-text action :: A data edit to contract 8.4 by the design's owner (recommend, suggest, advise, should, must, consider, revert, roll back, rollback, undo, pull, restore, stop, pause, disable, switch off, ship, hold off), a parametrized set of rows and the each-form test; every product action then goes through a typed `run_check` or a free-text action. Descriptive uses ("the app stopped") are refused too, at a rate that is unmeasured until the live run; paraphrases outside the list stay open and go to contract 8.8.
- Tie each other action to a registered sentence frame :: Closes the class by shape and not by words, as the investigate frame does. Larger: a frame for each of `provide_data`, `monitor`, `rerun_when_complete` and `split_by`, new rows, and more repairs for the model.
Recommended: Refuse a closed list of advice words outside a free-text action :: The decision of design 2 row 12 keeps the gate as the control on product actions; without a refusal of advice words outside it, the gate is optional for a model that writes "revert ..." as an observation. A closed list is the design's own method and is cheap; the third option is better in principle but costs a frame for each action.
Basis: planner
Built: Accept as a known pass (as built)
Meanwhile: Until decided the plan builds the first option: the class is disclosed under what is not verified and in the limits of T29, and nothing is refused.
Affects: T23, T29
Source: build notes, review of the whole plan (findings `GATE-03` and `VERB2-07`, recorded as a question).

### Q. Should the code read which figure plays which role in a sentence?

Key: roles
Status: open
Summary: A sentence that swaps the roles of its figures passes, because the checks ask only that some cited entry holds each figure.
Why: D2 asks that some cited entry holds each figure, and D6 reads "from A to B" only against the direction word. A sentence with the roles swapped therefore passes: `rose from 5,234.4 to 5,688.7` for a fall; the figures of a mix effect and of a rate effect written the one for the other; the change written as an end of its own interval; the two retention rates or the two window dates in the wrong order. In a test `31` of `43` swap attempts on additive sentences passed, and `23` of `151` on the retention rows. For a ratio metric the split of mix against rate is the product's causal claim. Design 15 says that code guarantees the figures, the cites and the bindings; for roles that is not true until they are read.
Example: A sentence writes the figure of the rate effect after "mix effect of" and the figure of the mix effect after "rate effect of". Each figure is held by a cited entry, so every check passes, and the report tells the opposite causal story.
Options:
- Disclose only (as built) :: No code. The class and its examples are listed under what is not verified and noted for the design's owner; the live run cannot show it either.
- Read the roles of the closed forms :: A slot reader in `verify_figures` and `verify_binding`, with test rows, for "from A to B" and "to B from A" against the cited base and current, the figure after "mix effect of", "rate effect of" and "change of", the pair after "interval" in order, and "X% against Y%" with the window dates in order (the frames already read slots, D13, so the mechanism exists). A model that orders words differently is refused and repaired once more; free wording stays open and is disclosed.
- Read the roles of the retention forms only :: The cheapest part and the one that matters for the causal claim (mix against rate): the D10 and D19 window forms. Additive sentences stay disclosed.
Recommended: Read the roles of the closed forms :: These are closed forms that the plan already parses, the swap of mix and rate is the one swap that inverts a causal story, and the wording "code guarantees the figures" is false for roles until it is built. If the owner wants it smaller, the retention forms.
Basis: planner
Built: Disclose only (as built)
Meanwhile: Until decided the plan builds the first option: the class is disclosed under what is not verified, in the README and in the limits of T36, and no role is read.
Affects: T19, T22, T36
Source: build notes, review of the whole plan (findings `VER1-02`, `VER1-03` and `GATE-06`, recorded as a question).

### Q. What should happen to the header key `retention.kind`, which changes nothing?

Key: kind
Status: open
Summary: The key `retention.kind` (`on`, `on_or_after`, `bracket a-b`) is validated and printed in the definition line, and it changes no cell state.
Why: The committed contract's table of header keys says that `.kind` feeds "cell states, intervals, the definition entry"; the code reads only `window_model` and `lag_days`. With `on_or_after` a cell stays open until `as_of`, and with `bracket a-b` it closes at the end of the cohort plus `b`, so a current-week cohort (at most a week old) is compared with a base-week cohort (between one and two weeks old) as if both were equally mature. The younger window is biased low, towards a false fall of retention, a false "distinguishable" and a false range. The three kinds give the same report apart from the printed kind, the file name and its hash.
Example: A retention file whose header says `retention.kind: on_or_after` gives the same retention row (`observable`) as one that says `on`, though the cells of its current-week cohorts are still open.
Options:
- Keep all three kinds and list the limit (as built) :: No code. The design's owner deletes `.kind` from the cell-state column of the contract's table, and the README and the limits say that the kind is printed, not read. A known silent bias stays; the report prints the kind in its definition line, so a reader is not blind to it.
- Build it :: Code in `cohorts.cell_state`, with test rows: with `on_or_after`, a same-age comparison across cohorts of different age is provisional; a bracket's last day is the cohort's end plus `b`. It needs decisions that the design did not take (what "observable" means for an open-ended cell), and `on_or_after` tables get no interval and no range.
- Refuse the two other kinds for a retention headline in this version :: About three lines and one test row. The contract's three values shrink to one in practice, and an export that uses another kind has to be cut again.
Recommended: Refuse the two other kinds for a retention headline in this version :: A silent bias towards a fall of retention is the worst failure for a diagnosis tool; a refusal is the cheapest, honest and reversible, and the design never decided how observable an open-ended cell is.
Basis: planner
Built: Keep all three kinds and list the limit (as built)
Meanwhile: Until decided the plan builds the first option and lists the limit "kind is printed, not read" in the README and under what is not verified.
Affects: T33, T34
Source: build notes, review of the whole plan (finding `SIGNAL-02`, recorded as a question).

### Q. Should a pp entry be quoted as points or as the fraction it holds?

Key: pp
Status: open
Summary: Every pp entry holds a fraction with six decimals under the label "(percentage points)", so a figure quoted as it stands is a bare fraction.
Why: A pp entry such as `change_pp` `-0.020846` is a fraction (of one), labelled "(percentage points)" with the unit `pp`; the draft prompt forbids the model any conversion. The quote `-0.020846 pp` is refused, the repair advice steers the model to write no unit, and the unit-less `-0.020846` passes: a published sentence may then carry a bare fraction that a reader takes as `0.02` or as `2` points. The correct form in points, `-2.08 pp`, needs the multiplication by a hundred that the prompt forbids. The table side (heads that say "x100 = pp") is recorded; the model's side was not.
Example: A model that quotes the entry of a fall of two points writes `-0.020846` and the sentence is kept; a reader of the report who sees `-0.020846` and no unit cannot tell a fraction from a figure in points.
Options:
- Write pp entries as points (x100) :: The label, the value and the quote agree: `_CLASSES['pp']` gets scale `100` and the row of `_SHIFT` for `('pp', 'pp')` becomes `0`. It touches the ledger, the heads of the tables, many reference rows and the committed contract's six-decimal pp class.
- Keep the fraction, label it and say so in the prompt :: One label string (for example "fraction; times a hundred = percentage points") and one prompt sentence: quote a pp entry times a hundred with `pp`, or as it stands with no unit; each with its test rows. The contract's label text changes (an owner edit); the checker's shift rule stays.
- Accept and list the limit (as built) :: No change; the live run shows how often the model writes a bare fraction. The median clause of a retention range stays as the entry prints it.
Recommended: Keep the fraction, label it and say so in the prompt :: The smallest change that makes the number mean what its label says; the first option rewrites a committed entry class.
Basis: planner
Built: Accept and list the limit (as built)
Meanwhile: Until decided the plan builds the third option and lists the limit in the README and under what is not verified.
Affects: T19, T33, T36
Source: build notes, review of the whole plan (finding `STAT1-01`, recorded as a question).

### Q. Should a day with no denominator in a rate series withhold the headline's range silently?

Key: zero
Status: open
Summary: A rate series with one day of zero denominator (`0/0`) makes the headline range `cannot_be_judged`, and nothing in the report says why.
Why: With one `0/0` day in the case's ratio table the run ends with status `ok` and exit code `0`, but the headline range becomes `cannot_be_judged` with `n` `0`: the table of the usual range loses its headline row, the looks line shrinks (`2,1` becomes `1,0`), and the blockers that rest on `beyond_all` (`no_change_log`, `five_percent_unreachable`) disappear, while the base-window row still prints `within, n=5`. The limits of T14 record the withhold and say that a literal reading of the sums of contract 4.1 would keep the day; it is in no blocker and in no question. The owner's answer "the defaults stay" keeps it as built.
Example: A ratio headline whose iOS series has one day of `0/0` is run once without it and once with it. The first run prints a usual-range row for the headline and lists `no_change_log`; the second prints no such row and no such blocker, and both end with status `ok`.
Options:
- Keep the day in the window sums, as contract 4.1 reads :: The range is computed. A day with no denominator adds nothing to a sum, so weekly windows are unaffected, and the history of a series no longer stops at the first such day.
- Withhold as built and say so in a named blocker :: One blocker (for example `range_not_judged`, cleared by "a table with every day's denominator above zero"), which is a contract 9.5 edit by the owner (the `24`th blocker), one test with the `0/0` day and one line in the limits of T14; the reader is told why the row is missing.
- Leave it as built, silent (as built) :: No change; a reader sees status `ok` and a table with one row fewer.
Recommended: Withhold as built and say so in a named blocker :: The withhold is a recorded default that stands; what is wrong is that nothing says that it happened.
Basis: planner
Built: Leave it as built, silent (as built)
Meanwhile: Until decided the plan builds the third option and records the withhold under what T14 does not verify.
Affects: T14
Source: build notes, review of the whole plan (finding `DEF-01`, recorded as a question).

### Q. How is a reversal of a ratio split defined?

Key: rev
Status: open
Summary: The code, contract 4.5 and the glossary state the rule of a reversal in three different ways.
Why: The code (`decompose.py`, the line that tests `len(both) >= 2`) needs at least two segments with a non-zero denominator in both windows, and the overall rate moving against all of them. Contract 4.5 and the row of contract 9.5 for the blocker `reversal` say "every segment with a non-zero base denominator", with no minimum and the base window only. The glossary of the plan said "rose in every segment and fell overall". The reading decides whether the blocker `reversal` is printed and whether the D10 form "although the rate rose in both" is accepted or refused. The plan recorded it once, as not confirmed with the owner.
Example: A split with two platforms, where one platform has no players in the current window and the other rose while the overall rate fell: by the code this is no reversal (one compared segment), by the letter of the contract it is one.
Options:
- Keep the code's reading and reword the glossary (as built) :: No code change; the glossary says "in every segment present in both windows, with at least two such segments", and the design's owner words the contract the same way. A reversal with one segment is vacuous (it needs two groups), and a segment that leaves does not count.
- Follow the contract to the letter :: One line in `decompose.py` (drop the minimum of two and test the base denominator only). A segment that leaves counts and a single segment can reverse; rows and the D10 forms change.
Recommended: Keep the code's reading and reword the glossary (as built) :: A Simpson reversal needs at least two compared groups, and counting segments that exist in one window only would make it an artefact of entry and exit.
Basis: planner
Built: recommended
Meanwhile: Until decided the plan builds the first option and words the glossary as the option says.
Affects: T11
Source: build notes, review of the whole plan (finding `DEF-03`, recorded as a question).

### Q. Are the closing lists of the limits of each task and of the mutation evidence kept?

Key: closing
Status: open
Summary: The closing part "What each task could not check" copies the limits of each task, and "Mutation evidence" repeats each task's Step 5.
Why: "What each task could not check" runs to `476` lines (about `70,900` characters and `300` items when it was counted) and copies the **Limits.** list of each task; its own introduction says that its counts are stale. "Mutation evidence" repeats each task's Step 5. The plan is scaffolding that is deleted after the live run. The review compared only the sections of T26 and T31 (`7` of `9` items the same), so a check of every item does not yet exist.
Example: Cutting the first part leaves each limit in its own task, where the engineer reads it while building; what is lost is one cross-task view of the limits, and the ranked list under "What is not verified" stays.
Options:
- Keep both (as built) :: No work; a long part to review that says again what the tasks say, with counts that are stale by its own admission.
- Cut them after a per-item check :: A script shows that every item of the closing list is present in its task's limits (any that is not is moved there); the subsections of "What is not verified" that are not per task and the totals sentence of the mutation table stay, and the two "How to read" paragraphs go. About `700` lines less; the script is the evidence for the cut.
Recommended: Cut them after a per-item check :: The project's working rules ask what would be missed without them; if the script shows nothing, nothing is. A cut needs its evidence, and the script has not run.
Basis: planner
Built: Keep both (as built)
Meanwhile: Until the script has run the plan builds the first option and keeps both parts.
Affects:
Source: build notes, review of the whole plan (finding `MIN-03`, recorded as a question).

### Q. What should a failed live run leave for the owner to record?

Key: livefail
Status: open
Summary: A live run that stops with exit code `4` (cut-off answer, refusal, wrong structure after the repairs) writes no folder and no log.
Why: T38 tells the operator to "record it whole: it is a result", but on exit `4` the package writes no output folder and no log: the paid raw answers are kept nowhere, and the error line holds only the list of violations (the model's unknown key names echoed uncapped, about `50` KB seen). The one run that the plan exists to learn from can end with nothing to record except a copy of the terminal.
Example: A model that answers the draft with a structure of its own is repaired twice and refused at the third attempt. The run prints one error line and exits `4`; the answers that were paid for are not on disk, and the operator has the error line and the exit code.
Options:
- Wording only: say what can be recorded (as built) :: T38 says what a failed run leaves (the exit code and the messages file, the copy of the error line) and that its raw answers are not kept. The echoed list of violations stays uncapped; a cap is one line in `repair.py` and a test.
- Write the raw answers to a file under the out folder :: The out folder has to be created after the paid calls (see {{q_out_check}}); a second place where provider output and input text land on disk; code and a test.
- Print each raw answer on the error line, escaped and capped :: A small change in the message of `repair.py` (each answer escaped by `_controls` and cut at a cap such as `20,000` characters); the run already copies stderr into its messages file, so the record is kept without a new file or folder.
Recommended: Print each raw answer on the error line, escaped and capped :: It keeps the one thing the run exists to find out, with no new file and no new place on disk.
Basis: planner
Built: Wording only: say what can be recorded (as built)
Meanwhile: Until decided the plan builds the wording of the first option, and T38 says that the raw answers of a failed run are not kept.
Affects: T09, T38
Source: build notes, review of the whole plan (finding `SAFE-04`, recorded as a question).

### Q. May diagnosis.json keep the model's raw answers?

Key: raw
Status: open
Summary: `diagnosis.json` holds each attempt's raw answer, its problems and the feedback sent, including sentences about figures that were withheld.
Why: The report of slice 1, in its plan tree, wrote a hash instead of the raw answer when a figure was withheld; slice 2 dropped that code and writes the response text, the problems and the feedback verbatim, while the Markdown prints only rule codes. The plan says on purpose that the raw answer is the only record of what the model said, but not that the guard of slice 1 was removed to keep it.
Example: A draft whose sentence states a figure that no entry holds is withheld, and the report's Markdown says only which rule refused it; `diagnosis.json` holds the whole sentence, figure included, and a reader of the JSON may take it for a result.
Options:
- Keep the raw answers and say so (as built) :: No code. T09's limits and the README say that `diagnosis.json` holds unverified model text; the JSON can hold figures that are not results, and it is the only record of what the model said.
- Store a hash of a withheld answer, as slice 1's report did :: A few lines and a test: when any entry is withheld, the response and the feedback are stored as a hash and not as text. The evidence of a failed answer is lost exactly when it is wanted (see {{q_livefail}}).
Recommended: Keep the raw answers and say so (as built) :: The live run needs them, and the Markdown already carries the guard where a reader looks.
Basis: planner
Built: recommended
Meanwhile: Until decided the plan builds the first option: T09's limits and the README say that `diagnosis.json` holds raw model answers.
Affects: T09
Source: build notes, review of the whole plan (finding `DER-06`, recorded as a question).

### Q. How should a run treat a segment, a column or a log scope that two inputs spell in different letter case?

Key: casespell
Status: open
Summary: A retention file that writes `ios` where the breakdown writes `iOS` withholds every figure of the run; a change log that writes `platform=ios` is not checked and names no cause.
Why: The inputs are joined by their exact spelling, and the contract is silent on letter case: its section 2.5 says only that the segment columns of a retention table hold `all` in the total rows, section 2.6 gives `scope not checkable` for a scope dimension that is not a column of the breakdown and says nothing of a value or of spelling, and section 6 describes `rows_complete` without naming spelling. The plan treats each place where a spelling can differ in its own way, and each was run on the case.

First, a retention segment value or column name that differs from the breakdown's only in letter case fails the check `rows_complete` (`missing or duplicate rows`) with the reason `retention platform=ios and breakdown platform=iOS differ only in letter case`, and every figure of the run reads `withheld (check failed: missing or duplicate rows)`, the headline of daily active players too, although that headline never reads the retention table. The {{gl_fix_run}} for the critique of the whole plan chose a failed check and not a note. With that one check switched off in a copy of the code, the headline reads `5688.7` against `5234.4`, as on the unedited case, the retention and installs tables print the row under the file's spelling `ios`, and two printed reasons name a wrong cause: `the scope is not a segment column of the retention table` and `new players were not read`, the second with a blocker that says it clears with a retention table, which was given.

Second, a change-log scope written `platform=ios` fails nothing: the two iOS events read `scope not checkable`, the gate of `ev5`, open on the unedited case, reads `closed at condition 3: the scope's share was not read`, and the looks line reads `2 of 6 looks exceeded` where the unedited case reads `3 of 7 looks exceeded`. No line says that letter case is the cause, and the change log, which an analyst is likelier to type by hand (believed), is the one input that no check covers.

Third, a retention total written `All` is refused by the reader with a message that says to write `all`, so that spelling is named right. How often the owner's tools write a segment in different letters is not known: no real export has been seen.
Example: A retention export that writes `ios` and `android` beside a breakdown that writes `iOS` and `Android`. As built, every figure of the report reads `withheld (check failed: missing or duplicate rows)` until the analyst edits a file. A change log that writes `platform=ios` gives a report with the iOS events `scope not checkable` and one look fewer, and nothing says why. Under the second option the first would print the figures of daily active players and a line that says the iOS retention and installs were not joined because the two files spell the value in different letters, and the second would name the same cause in the event's reason (not built, not run).
Options:
- Exact spelling; the retention file fails `rows_complete`, the log scope reads `scope not checkable` with no cause (as built) :: No change. A letter-case slip in the retention file withholds every figure of the run; the same slip in the log closes the event's gate and drops a look, and no line names the cause.
- Exact spelling; name the letter case as the cause and fail nothing for it :: In T34 `_other_letters` of `quality.py` no longer fails `rows_complete`; the retention-derived lines (installs, contrast, rival fit) say in their reason that the segment was not joined because the two files spell it in different letters, with both spellings, and its spelling rows change. For the log, `relations` of `events.py` (T26) would have to tell an event whose scope differs from a breakdown value only in letter case from one that matches nothing, and the reason `scope not checkable` (made in `_evidence_level` of `tables.py`, built in T27) and the reason of the gate (made in `_scope_read` of `gates.py`, built in T28) would name that value; the T26 row of `platform=ios` for `iOS` changes with them. This reach is read from where those strings are made and not tried (believed): the later tasks that quote the two functions again (T28, T29, T32 and T34 for the first, T32, T34 and T35 for the second) would carry the same edit. The two reasons that now name a wrong cause are corrected, and the figures of daily active players print.
- Fold letter case in both joins :: The retention segment and the log scope are matched to the breakdown's spelling with case folded and printed in the breakdown's spelling with a note; a breakdown that holds two spellings of one value is refused. Believed to touch `quality.py`, `events.py`, the retention join and their tests (T26, T34); not tried. The ledger then names a segment by a spelling that the file did not write.
Recommended: Exact spelling; name the letter case as the cause and fail nothing for it :: The headline of daily active players never reads the retention table, so a spelling difference is no hole under a printed figure, and one rule then covers the retention file and the log. It costs the rows named above, and a run then prints retention lines that are not joined to the breakdown, each saying why; a fold would hide the difference instead. How often the spellings differ is unknown until real exports are seen.
Basis: planner
Built: Exact spelling; the retention file fails `rows_complete`, the log scope reads `scope not checkable` with no cause (as built)
Meanwhile: The plan builds the first option: T34 builds the failed check, and T26, T27 and T28 build the event's missing relation and its two reasons without a cause; the contract is not edited.
Affects: T26, T27, T28, T29, T32, T34, T35
Source: build contract amendment on the second fix run (item n, the check on letter case); the owner-question gather for this text, candidates on spelling and on the total row.

### Q. May the name of an event that holds a word of another class be written in the sentence that must begin with it?

Key: event_names
Status: open
Summary: A sentence about an event begins with its name, and a name that holds a listed word of another class, such as `Big sale` or `Major update`, is refused on that word.
Why: Rule D13 makes a sentence of kind `describes` or `coincides` about an event begin with the event's name. The contract's `Event nouns` (section 8.4) allows, when the event's entry is cited, the kind words and `the words of the declared event's own text`, and names no class; its D12 row says `a cited event's text or kind`. The plan reads that as the closed-world words of D12 only (the {{gl_fix_run}} for the critique of the whole plan), so a name that holds a listed word of another class cannot be written. Tried on `30` event names in both kinds (`describes` and `coincides`), in the sentence `<name> is dated 2026-11-19.` with an event entry of that name declared, the same six were refused in each: `Major update`, `Big update`, `Big sale` and `Major release 4.0` as a D6 quantifier (`major`, `big`), `Good Friday release` as a D6 quantifier (`good`), and `Boost weekend` as D14 causal wording (`boost`); the other `24` passed, among them `Launch`, `Season 2 launch`, `Black Friday`, `Free weekend`, `Mega sale`, `Flash sale` and `Hotfix 3.4.1`. A name with a closed-world word passes because that word is the event's own. The refusal asks the model to `write the figure of the cited entry`, which a name cannot be, and a sentence that does not begin with the name is refused by the D13 frame, so rewording cannot repair it. Not run: what a run does with such a sentence after its repairs (believed: it is dropped), and the apposition that D13 allows after the name.
Example: The change log holds a release dated `2026-11-19`, scope `platform=iOS`, text `Major update: new tutorial`. D13 makes a sentence about it begin with `Major update`, and `Major update is dated 2026-11-19.` is refused as a D6 quantifier (`major`); the event is still in the tables that code prints, but no model sentence names it. Renamed `Spring update` in the log, it is named.
Options:
- Closed-world words only (as built) :: No change. A name that holds a listed word of another class is never written in a model sentence; the owner renames the event in the change log. The T36 limits say so, and the contract's `Event nouns` row is revised to say closed-world only.
- Exempt the name phrase of the declared event, written whole, in a sentence that cites its entry :: The name is taken out before the class scan, like a registered phrase; the description and the kind stay closed-world only, so a description that holds `caused` or `after` still allows nothing. One removal in `verify_claims.py`; the row that refuses `Boost weekend started on 2026-11-20.` as D14 causal because of its own name is replaced by rows that allow the name and still refuse `boosted` after it, with rows for `Big sale` and `Major update`. A causal word that the log itself puts in a name then passes in the name.
- Exempt the whole own text of the declared event, as the contract's wording reads literally :: A log text that holds `caused`, `due to` or `after` lets the model write those words in a sentence about the event; this reopens what the fix run closed.
Recommended: Exempt the name phrase of the declared event, written whole, in a sentence that cites its entry :: The frame forces the model to write the name, a name is the log's words and not the model's, and one written whole is as narrow as the quotations that the contract already exempts in a premise sentence; the description stays closed, so no causal word comes in through it. How often a real log holds such a name is unknown: no real log has been seen.
Basis: planner
Built: Closed-world words only (as built)
Meanwhile: The plan builds the first option: T30 and T36 refuse such a name, T36 says so in its limits, and whoever keeps the log renames the event (for instance `Big sale` to `Mega sale`, which passed) so that a sentence can name it. The contract is not edited.
Affects: T30, T36
Source: build contract amendment on the second fix run (item j, event nouns); the owner-question gather for this text, candidate on event-name words.
