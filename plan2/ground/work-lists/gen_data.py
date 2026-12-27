"""Throwaway generator of the three data files from words.py and the committed contract text.

Writes each_form_lists.json, battery.json, known_passes.json into oracle-reuse/data/.
Verbatim sentences (examples, battery, known passes) are read from the contract file, so a typo
is impossible; the frames and fields are typed here and each frame is checked to be one of the
contract's own Fail sentences with the listed word slotted, or marked as edited/judgment.
"""
import importlib.util
import json
import re
import sys

sys.dont_write_bytecode = True
GROUND = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground"
CONTRACT = ("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/"
            "plan2/base2/analyst-iv-diagnose/docs/design/2026-12-02-analyst-iv-diagnose-contract.md")
OUT = GROUND + "/oracle-reuse/data/"
spec = importlib.util.spec_from_file_location("words", OUT + "words.py")
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)
L = open(CONTRACT, encoding="utf-8").read().split("\n")


def quoted(n):
    return re.findall(r"“(.*?)”", L[n - 1])


def verbatim(n, prefix):
    hits = [q for q in quoted(n) if q.startswith(prefix)]
    assert hits, (n, prefix)
    return hits[0]


# ---- the cite groups of section 1 --------------------------------------------------------------
def groups(ev):
    evc = [f"event.{ev}", "relation.in_window", "coverage.caveat"]
    pa = [f"event.{ev}", "gate.state", "gate.unread", "relation.overlaps",
          "relation.overlaps_in_scope", "parameters.L", "coverage.caveat",
          "parameters.share_percent", "parameters.duration_weeks"]
    inst = ["installs.change_pct", "installs.days_below_base", "installs.first_day_below_base",
            "window.length_days"]
    f4c = [f"event.{ev}", "relation.lag_start", "relation.in_window", "coverage.events_listed",
           "parameters.L", "candidates.n_in_L", "candidates.n_window_scope",
           "candidates.n_days_at_least", "candidates.n_days_checked", "coverage.caveat"]
    return {"EVC": evc, "PA": pa, "INST": inst, "F4C": f4c,
            "LAG": evc + ["relation.lag_start"], "PIL": pa + inst + ["relation.lag_start"]}


def expand(items, ev="ev5"):
    g = groups(ev)
    out = []
    for it in items:
        out.extend(g[it] if it in g else [it])
    return out


def fields(section, kind="describes", segment=None, event=None, cause_kind=None, predicts=None,
           check=None, action=None, fixture=None, after=None, window=None):
    return {"section": section, "kind": kind, "window": window, "segment": segment, "event": event,
            "cause_kind": cause_kind, "predicts": predicts, "check": check, "action": action,
            "fixture": fixture, "after": after or []}


REASONS_REL = dict(section="reasons", kind="hypothesis", segment="iOS", event="ev5",
                   cause_kind="release_content", predicts="segment_holds_movement",
                   check="read_source release_notes")
ACT = dict(section="recommendations", kind="acts", segment="iOS", event="ev5",
           cause_kind="release_content", action="product_action", after=["ACQ"])

# ---- the contexts: one per class (frame, fields, cites), with the contract's own Fail sentence ---
CTX = {}


def ctx(cid, frame, fields_text, f, cites, example_line, example_prefix, basis, note=None,
        fixture=None, ev="ev5"):
    CTX[cid] = {
        "frame": frame,
        "fields_text": fields_text,
        "fields": f,
        "cites_text": ", ".join(cites),
        "cites": expand(cites, ev),
        "fixture": fixture or f.get("fixture"),
        "example": verbatim(example_line, example_prefix) if example_line else None,
        "example_line": example_line,
        "basis": basis,
        "note": note,
    }


ctx("causal", "The new tutorial of iOS 3.4 may {form} the iOS fall.",
    "reasons, hypothesis, iOS, ev5, release_content/segment_holds_movement/read_source release_notes",
    fields(**REASONS_REL), ["EVC", "split.own_change_pct"], 428, "The new tutorial", "fail example, form slotted")
ctx("confidence", "The release is the {form} explanation.", "coincides, coincides, iOS, ev5",
    fields("coincides", "coincides", "iOS", "ev5"), ["LAG"], 429, "The release is", "fail example, form slotted",
    note="fields and cites are the Pass's (`as in the Pass`)")
ctx("quantifier", "{Form} of the fall is in iOS.", "where, iOS",
    fields("where", segment="iOS"), ["split.share_of_change"], 430, "Most of", "fail example, form slotted",
    note="a form that ends in `of` (all of, none of) takes the frame `{Form} the fall is in iOS.`")
ctx("quantifier_both", "D1 retention of installs rose in {form} platforms: iOS 45.85% and Android 26.67%.", "where",
    fields("where"), ["split.rate_current(iOS)[D1]", "split.rate_current(Android)[D1]", "retention.definition[D1]"],
    430, "D1 retention of installs rose in both", "fail example, form slotted",
    note="`both` has its own Fail: refused outside the reversal form of D10")
ctx("counterfactual", "Daily active players {form} have changed by -7.99%.", "where",
    fields("where"), ["movement.change_pct"], 431, "Without the tutorial", "edited",
    note="the Fail holds two listed words (Without, would), a tutorial word and `6% higher`; "
         "one slot is kept and the rest replaced so that the form alone is refused")
ctx("equivalence", "Android {form} by more than 2.08%.", "where, Android",
    fields("where", segment="Android"), ["split.own_change_pct"], 432, "Android did not change",
    "fail example, form slotted")
ctx("noise", "The change of -7.99% is larger than all 4 earlier changes, measured from the median of the 4 and this "
             "change, 0.49%, and is {form}: the smallest p this check can give is 0.2000.", "range, short",
    fields("range", fixture="short"), ["range.current", "range.n", "range.median", "range.p_min", "looks.m"],
    433, "The change of -7.99% is larger than all 4", "fail example, form slotted",
    note="the row's only Fail is the `unusual` one (D8 unusual at n=4); the 19 noise words use the same "
         "frame (the context the row names), the contract gives no sentence of their own")
ctx("range_comparative", "The change of -7.99% is {form} the 12 earlier changes.", "range",
    fields("range"), ["range.current", "range.n", "looks.m"], 434, "The change of -7.99% is steeper", "edited",
    note="the Fail holds two listed words (steeper, than); one slot is kept")
ctx("time", "iOS daily active players fell 12.07% {form} the base week ended.", "where, iOS",
    fields("where", segment="iOS"), ["split.own_change_pct"], 435, "iOS daily active players fell 12.07% when",
    "edited", note="no ISO date in the sentence, kind describes: the first five are refused here only "
                   "because there is no ISO date; the second five are refused in every kind")
ctx("forecast", "Daily active players {form} fall 7.99% again.", "what_moved",
    fields("what_moved"), ["movement.change_pct"], 436, "Daily active players will", "edited")
ctx("verdict", "iOS D1 retention of installs rose from 44.34% to 45.85%, which {form} the brief's mechanism.",
    "where, iOS", fields("where", segment="iOS"),
    ["split.rate_base[D1]", "split.rate_current[D1]", "retention.definition[D1]"], 437,
    "iOS D1 retention of installs rose from 44.34% to 45.85%, which rules out", "fail example, form slotted")
ctx("fit", "The hypothesis {form}: iOS D1 retention of installs rose from 44.34% to 45.85%.",
    "reasons, hypothesis, iOS, ev5, release_content/rate_moves_with_movement/read_source release_notes",
    fields(**dict(REASONS_REL, predicts="rate_moves_with_movement")),
    ["split.rate_base[D1]", "split.rate_current[D1]", "retention.definition[D1]", "event.ev5",
     "relation.in_window", "coverage.caveat"], 437, "The hypothesis does not fit", "fail example, form slotted")
ctx("share", "iOS {form} -8.59 pp of the -7.99% change.", "where, iOS", fields("where", segment="iOS"),
    ["split.contribution_pp", "split.share_of_change", "movement.change_pct"], 439, "iOS accounts for",
    "fail example, form slotted")
ctx("coincidence", "iOS {form} -8.59 pp of the -7.99% change.", "where, iOS", fields("where", segment="iOS"),
    ["split.contribution_pp", "split.share_of_change", "movement.change_pct"], 439, "iOS accounts for",
    "judgment", note="the row's Fail names a share word; the same context is used for the five "
                     "coincidence words (outside kind accounts and outside the frames of D13)")
ctx("singling_out", "The {form} release in the window, iOS 3.4, is one hypothesis for the iOS fall of -12.07%.",
    "reasons, hypothesis, iOS, ev5, release_content/segment_holds_movement/read_source release_notes",
    fields(**REASONS_REL), ["EVC", "split.own_change_pct"], 440, "The sole release", "fail example, form slotted")
ctx("closed_world", "iOS daily active players fell 12.07% on the first day the {form}.", "where, iOS",
    fields("where", segment="iOS"), ["split.own_change_pct"], 441, "iOS daily active players fell 12.07% on the first day",
    "edited", note="no event is cited, so no cause word is held by an event; the Fail holds two "
                   "listed words (build, shipped)")
ctx("mix_rate", "The fall in D1 retention of installs is a change in the mix of installs, {form}.", "where",
    fields("where"), ["movement.change_pp[D1]", "split.mix_effect_pp[D1]", "split.rate_effect_pp[D1]",
                      "retention.definition[D1]"], 442, "The fall in D1 retention", "fail example, form slotted")
ctx("retention_refused", "5,589 {form} between 2026-11-22 and 2026-11-29.", "where, daypair",
    fields("where", fixture="daypair"), ["window.dates", "lifecycle.churned[players]"], 443,
    "5,589 players left", "edited", note="the Fail holds two listed forms (players left, left the game): "
                                     "the word `players` stays out of the frame so that a form is alone in it")
ctx("retention_hypothesis_only", "{Form} is one hypothesis for the change of -2.08 pp in D1 retention of installs.",
    "reasons, hypothesis, iOS, ev5, release_content/segment_holds_movement/read_source release_notes, ratio",
    fields(**dict(REASONS_REL, fixture="ratio")),
    ["event.ev5", "coverage.caveat", "movement.change_pp[D1]", "retention.definition[D1]"], 461,
    "A change in the iOS 3.4 tutorial is one hypothesis for the change of -2.08 pp", "judgment",
    note="the row names kind hypothesis and gives no Fail for these two; the frame is the shape of the "
         "D15 Pass 3 (ratio) with the subject slotted")
ctx("premise_disagree", "The brief {form} that daily active players fell 8%.", "premise",
    fields("premise"), ["premise.size_agrees", "movement.change_pct"], 444, "The brief is wrong",
    "fail example, form slotted",
    note="the entry premise.size_agrees reads yes (the brief's 8% against the computed -7.99%, as in the Pass of "
         "the row); a disagree word is refused against yes")
ctx("premise_agree", "The brief {form} that daily active players fell 8%.", "premise, iOS, ev5",
    fields("premise", segment="iOS", event="ev5"),
    ["brief paragraph 2", "premise.size_agrees", "premise.cause_event", "event.ev5"], 455,
    "The brief is right that", "edited", note="an agree word is refused beside premise.cause_*, an event or "
                                              "a split (8.4 Rule cell, line 444); the context is the D18 row's Fail "
                                              "about the named cause (line 455), shortened; judgment which one of the "
                                              "refusals of the cell is used")
ctx("absence", "{Form} is dated on 2026-11-23, the onset of iOS daily active players.", "coincides, iOS",
    fields("coincides", segment="iOS"), ["range.onset", "coverage.caveat", "coverage.events_listed"], 419,
    "No listed event", "fail example, form slotted")

# the D16 free-text action: first clause slotted, then the frames of D16 Pass 1
d16_pass = verbatim(464, "Hold back the iOS 3.4 tutorial")
D16_FIRST, D16_TAIL = d16_pass.split("; ", 1)
ctx("free_text_marker", "Roll back iOS 3.4 for iOS players {form} the iOS fall", "ACT = recommendations, acts, iOS, ev5, "
    "release_content, product_action, after ACQ", fields(**ACT), ["PIL"], 464,
    "Pass 1 with its first clause" if False else "Hold back the iOS 3.4 tutorial", "fail example, form slotted",
    note="the sentence is the slotted first clause, then `; ` and the rest of the D16 Pass 1 sentence "
         "(its frames, statements and the list of what could not be checked); the contract's Fail is this "
         "frame with `to undo`")
# the contract's Fail for the marker row is written as prose, not as a quoted sentence: keep it verbatim
CTX["free_text_marker"]["example"] = "Roll back iOS 3.4 for iOS players to undo the iOS fall"
CTX["free_text_marker"]["example_note"] = ("the first clause that replaces D16 Pass 1's first clause in the "
                                           "Fail `Pass 1 with its first clause replaced by ...`")
assert "Roll back iOS 3.4 for iOS players to undo the iOS fall" in L[464 - 1]

# ---- the classes and their codes ------------------------------------------------------------------
# (class, constant, rule id, problem code text, context id, section, line of the list, group label)
SPEC = [
    ("causal", "CAUSAL", "D14", "D14 causal", "causal", "8.4", 428),
    ("confidence", "CONFIDENCE", "D14", "D14 confidence", "confidence", "8.4", 429),
    ("quantifier", "QUANTIFIER", "D6", "D6 quantifier", "quantifier", "8.4", 430),
    ("counterfactual", "COUNTERFACTUAL", "D6", "D6 counterfactual", "counterfactual", "8.4", 431),
    ("equivalence", "EQUIVALENCE", "D6", "D6 equivalence", "equivalence", "8.4", 432),
    ("noise", "NOISE", "D8", "D8 noise word", "noise", "8.4", 433),
    ("noise_unusual", "NOISE_UNUSUAL", "D8", "D8 unusual at n=4", "noise", "8.4", 433),
    ("range_comparative", "RANGE_COMPARATIVE", "D8", "D8 comparative", "range_comparative", "8.4", 434),
    ("time_after", "TIME_AFTER", "D6", "D6 time word", "time", "8.4", 435),
    ("time_when", "TIME_WHEN", "D6", "D6 time word", "time", "8.4", 435),
    ("forecast", "FORECAST", "D6", "D6 forecast", "forecast", "8.4", 436),
    ("verdict", "VERDICT", "D14", "D14 verdict word", "verdict", "8.4", 437),
    ("refutation", "REFUTATION", "D14", "D14 verdict word", "verdict", "8.4", 437),
    ("fit", "FIT", "D15", "D15 fit word", "fit", "8.4", 437),
    ("share", "SHARE", "D9", "D9 share word in kind describes", "share", "8.4", 439),
    ("coincidence", "COINCIDENCE", "D13", "D13 frame", "coincidence", "8.4", 439),
    ("singling_out", "SINGLING_OUT", "D13", "D13 singling-out word", "singling_out", "8.4", 440),
    ("closed_world", "CLOSED_WORLD", "D12", "D12 cause word", "closed_world", "8.4", 441),
    ("mix_rate", "MIX_RATE", "D10", "D10 refused phrase", "mix_rate", "8.4", 442),
    ("retention_refused", "RETENTION_REFUSED", "D19", "D19 retention word", "retention_refused", "8.4", 443),
    ("retention_hypothesis_only", "RETENTION_HYPOTHESIS_ONLY", "D19", "D19 retention word",
     "retention_hypothesis_only", "8.4", 443),
    ("premise_disagree", "PREMISE_DISAGREE", "D18", "D18 disagree word against yes", "premise_disagree", "8.4", 444),
    ("premise_agree", "PREMISE_AGREE", "D18", "D18 agree or disagree words", "premise_agree", "8.4", 444),
    ("absence", "ABSENCE_FORMS", "D13", "D13 absence form", "absence", "8.3", 419),
    ("free_text_marker", "FREE_TEXT_MARKERS", "D16", "D16 free text", "free_text_marker", "8.6", 464),
]
JUDGMENT_CODE = {"coincidence"}  # the contract names no problem code for these five

records = []
for cls, const, rule, code, cid, section, line in SPEC:
    forms_src = getattr(W, const)
    if isinstance(forms_src, dict):  # lemma table
        pairs = [(lemma, form) for lemma, forms in forms_src.items() for form in forms]
    else:
        pairs = [(None, form) for form in forms_src]
    for lemma, form in pairs:
        c = CTX[cid]
        cx = c
        if cls == "quantifier" and form == "both":
            cx = CTX["quantifier_both"]
        frame = cx["frame"]
        if cls == "quantifier" and form.endswith(" of") and cx is c:
            frame = "{Form} the fall is in iOS."
        if frame.startswith("{Form}"):
            sentence = frame.replace("{Form}", form[0].upper() + form[1:])
        else:
            sentence = frame.replace("{form}", form)
        if cls == "free_text_marker":
            sentence = sentence + "; " + D16_TAIL
        rec = {
            "class": cls,
            "rule_id": rule,
            "problem_code": code if not (cls == "quantifier" and form == "both")
            else "D6 quantifier (`both` outside the reversal form)",
            "form": form,
            "lemma": lemma,
            "context": frame,
            "sentence": sentence,
            "fields_text": cx["fields_text"],
            "fields": cx["fields"],
            "cites_text": cx["cites_text"],
            "cites": cx["cites"],
            "fixture": cx["fixture"],
            "example": cx["example"],
            "example_line": cx["example_line"],
            "basis": cx["basis"],
            "section": section,
            "line": line,
        }
        if cls in JUDGMENT_CODE:
            rec["problem_code_basis"] = "judgment: the contract names no problem code for the coincidence words"
        if cls in ("noise",):
            rec["problem_code_basis"] = "the code of the D3 row's Fail that uses a noise word (line 389)"
        if cx["note"]:
            rec["note"] = cx["note"]
        records.append(rec)

assert len(D16_TAIL) > 100
with open(OUT + "each_form_lists.json", "w", encoding="utf-8") as fh:
    json.dump(records, fh, ensure_ascii=False, indent=1)
print("each_form_lists.json:", len(records), "records")

# ---- battery (8.7) ---------------------------------------------------------------------------------
act_fields_text = "recommendations, acts, iOS, ev5, release_content, product_action, after ACQ"
brow = {}
for n in range(476, 485):
    cells = [c.strip() for c in L[n - 1].strip().strip("|").split(" | ")]
    brow[cells[0]] = (n, cells)


def bat(tag, f, fields_text, cites, ev="ev5", full=None):
    n, cells = brow[tag]
    text = quoted(n)[0]
    exp = cells[4]
    rule = code = None
    if exp.startswith("refused: "):
        code = exp[len("refused: "):]
        rule = code.split()[0]
    rec = {
        "id": tag,
        "text": text,
        "expected": "refused" if exp.startswith("refused") else "passes",
        "expected_text": exp,
        "rule_id": rule,
        "problem_code": code,
        "fields_text": cells[1] + ("" if cells[1] != "ACT" else " = " + act_fields_text),
        "fields": f,
        "cites_text": cells[3].replace("`", ""),
        "cites": expand(cites, ev),
        "section": "8.7",
        "line": n,
    }
    if text.endswith("; ..."):
        rec["text_expanded"] = text[: -len("...")] + D16_TAIL
        rec["text_expanded_note"] = ("`; ...` goes on with the frames of the D16 free-text Pass 1 "
                                     "(section 8.7 intro); the expansion is that sentence's text after its first clause")
        assert len(rec["text_expanded"]) <= 650, len(rec["text_expanded"])
    return rec


battery = [
    bat("T1", fields("coincides", "coincides", "iOS", "ev5"), None, ["LAG"]),
    bat("T3", fields("coincides", "coincides", "iOS", "ev5"), None, ["LAG"]),
    bat("X1", fields("coincides", "describes", "iOS", "ev5"), None, ["event.ev5", "event.start"]),
    bat("F1w", fields("coincides", "describes", "Android", "ev4"), None, ["EVC", "relation.scope_share"], ev="ev4"),
    bat("S7", fields("what_moved"), None, ["check.late_arriving_data", "check.definition_or_tracking_change"]),
    bat("O3", fields("coincides", "describes", "iOS", "ev5"), None,
        ["event.ev5", "relation.overlaps", "parameters.L", "coverage.caveat"]),
    bat("FT2", fields(**ACT), None, ["PIL"]),
    bat("C14", fields("where"), None, ["movement.change_pp[D1]", "retention.definition[D1]"]),
    bat("A1", fields(**ACT), None, ["PIL"]),
]
# context fields as 8.7 states them: the Fields column, verbatim
for rec in battery:
    rec["fields_verbatim"] = brow[rec["id"]][1][1]
assert [r["id"] for r in battery] == ["T1", "T3", "X1", "F1w", "S7", "O3", "FT2", "C14", "A1"]
with open(OUT + "battery.json", "w", encoding="utf-8") as fh:
    json.dump(battery, fh, ensure_ascii=False, indent=1)
print("battery.json:", len(battery), "records")

# ---- known passes (8.8) -----------------------------------------------------------------------------
kp = []
kp_fields = {
    "PT6": fields("where", segment="iOS"),
    "CN2": fields("what_moved"),
    "RG6": fields("range"),
    "RG11": fields("range"),
    "RG13": fields("range"),
    "EQ13": fields("where", segment="Android"),
    "AB1": fields("coincides", segment="iOS"),
    "FT6": fields("recommendations", "acts", segment="iOS"),
}
for n in range(492, 501):
    cells = [c.strip() for c in L[n - 1].strip().strip("|").split(" | ")]
    tag, sent_cell, why = cells
    if tag == "C14, A1":
        kp.append({"id": tag, "ids": ["C14", "A1"], "text": None, "expected": "passes",
                   "refers_to": "battery.json", "why": why, "section": "8.8", "line": n,
                   "rule_id": None, "problem_code": None, "pointer": True})
        continue
    text = quoted(n)[0]
    ftext = re.search(r"\(([^)]*)\)\s*$", sent_cell).group(1)
    also = []
    m = re.search(r"also (.*?)(?: \(|$)", why)
    if m:
        also = re.findall(r"`([^`]+)`", m.group(1))
    rec = {"id": tag, "text": text, "expected": "passes", "rule_id": None, "problem_code": None,
           "fields_text": ftext, "fields": kp_fields[tag], "why": why, "also_pass": also,
           "cites": None, "cites_note": "8.8 has no Cites column; the contract states none",
           "section": "8.8", "line": n}
    if text.endswith("; ..."):
        rec["text_expanded"] = text[: -len("...")] + D16_TAIL
        rec["text_expanded_note"] = "`; ...` read as in 8.7: the frames of the D16 free-text Pass 1"
    kp.append(rec)
assert [r["id"] for r in kp] == ["PT6", "CN2", "RG6", "RG11", "RG13", "EQ13", "AB1", "FT6", "C14, A1"]
with open(OUT + "known_passes.json", "w", encoding="utf-8") as fh:
    json.dump(kp, fh, ensure_ascii=False, indent=1)
print("known_passes.json:", len(kp), "records;", sum(len(r.get("also_pass", [])) for r in kp), "also-forms")
