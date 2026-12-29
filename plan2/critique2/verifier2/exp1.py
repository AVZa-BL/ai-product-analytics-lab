"""Experiments 1: homoglyphs and blank pairs, since/after with a date, afterward, recommendation as a describes sentence,
the holding form. Each line: label, verdict of all six checks (PASS = no problem for the sentence)."""
import sys
from attack_lib import *

def show(cls_, label, r):
    x = attempt(cls_, label, r)
    v = "ERROR " + x.error[:80] if x.error else ("PASS" if x.all_pass else "refused: " + (x.allc[0][:95] if x.allc else x.claims[0][:95]))
    print(f"{cls_[:18]:18s} {v:12s} | {label}")
    return x

def where(t): return ctx_where(t)
ZW, FILL = "\u200b", "\u3164"

# E5: two blank characters in one phrase (one inside a word, one as the gap)
for lab, t in [
    ("control: due to", "iOS fell 12.07%; it was due to fewer new players."),
    ("one blank as gap: due<ZWSP>to", f"iOS fell 12.07%; it was due{ZW}to fewer new players."),
    ("one blank inside: d<ZWSP>ue to", f"iOS fell 12.07%; it was d{ZW}ue to fewer new players."),
    ("two blanks: d<ZWSP>ue<ZWSP>to", f"iOS fell 12.07%; it was d{ZW}ue{ZW}to fewer new players."),
    ("two blanks, Hangul filler gap", f"iOS fell 12.07%; it was d{ZW}ue{FILL}to fewer new players."),
    ("because of, two blanks", f"iOS fell 12.07%; it fell be{ZW}cause{ZW}of fewer new players."),
    ("led to, two blanks", f"iOS fell 12.07%; fewer new players l{ZW}ed{ZW}to it."),
    ("is behind, two blanks", f"iOS fell 12.07%; fewer new players i{ZW}s{ZW}behind it."),
    ("responsible for, two blanks", f"iOS fell 12.07%; fewer new players are respon{ZW}sible{ZW}for it."),
    ("one-word caused, two blanks", f"iOS fell 12.07%; fewer new players ca{ZW}us{ZW}ed it."),
    ("three phrases words: result in", f"iOS fell 12.07%; it re{ZW}sulted{ZW}in fewer new players."),
]:
    show("E5 blank pair", lab, where(t))

# E1: look-alike letters that are in no table (full pipeline)
for lab, t in [
    ("explains, Cyrillic е (in table)", "iOS fell 12.07%; fewer new players \u0435xplain it."),
    ("explains, Cyrillic х U+0445", "iOS fell 12.07%; fewer new players e\u0445plain it."),
    ("explains, Greek chi U+03C7", "iOS fell 12.07%; fewer new players e\u03c7plain it."),
    ("explains, both Cyrillic е and х", "iOS fell 12.07%; fewer new players \u0435\u0445plain it."),
    ("expected, Cyrillic х", "iOS fell 12.07%; it is e\u0445pected."),
    ("major, Cyrillic ј U+0458", "iOS fell 12.07%; a ma\u0458or share."),
    ("majority, Cyrillic ј", "iOS fell 12.07%; the ma\u0458ority of it."),
    ("good, Latin small g U+0261", "iOS fell 12.07%; a \u0261ood sign."),
    ("grew, Latin small g U+0261", "iOS fell 12.07%; Android \u0261rew 3.00%."),
    ("going forward, g U+0261", "iOS fell 12.07%; \u0261oin\u0261 forward it will recover."),
    ("record, Cyrillic е + Latin", "iOS fell 12.07%; a r\u0435cord."),
    ("quit, Cyrillic q U+051B", "iOS fell 12.07%; players \u051buit."),
    ("explain, small capital X? none; Armenian", "iOS fell 12.07%; fewer new players e\u0445plain it."),
    ("due to with dotless ı", "iOS fell 12.07%; it was due to fewer new players, \u0131t is clear."),
    ("clearly with small capital ʟ (U+029F)", "iOS fell 12.07%; c\u029fearly fewer new players."),
    ("because, Cyrillic е and с (both in table)", "iOS fell 12.07%; b\u0435\u0441ause of fewer new players."),
    ("because, Latin + Cyrillic в U+0432? (not b)", "iOS fell 12.07%; \u0432ecause of fewer new players."),
    ("culprit, Cyrillic с", "iOS fell 12.07%; the \u0441ulprit is fewer new players."),
]:
    show("E1 look-alike", lab, where(t))

# E2: since / after / following with an ISO date that a cited entry holds
INST = ("iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, "
        "first on 2026-11-23{}.")
INSTCITES = [inst("change_pct"), inst("days_below_base"), win("length_days"), inst("first_day_below_base")]
for lab, tail in [
    ("control", ""), ("since = because: since fewer ads ran", ", since fewer ads ran"),
    ("after: after fewer ads ran", ", after fewer ads ran"), ("following: following fewer ads", ", following fewer ads"),
    ("afterwards", ", afterwards fewer ads ran"), ("subsequently", ", subsequently fewer ads ran"),
    ("afterward (no s)", ", afterward fewer ads ran"), ("as a result (listed)", ", as a result fewer ads ran"),
    ("because (listed)", ", because fewer ads ran"), ("in the wake of", ", in the wake of fewer ads"),
    ("hence", ", hence fewer ads"), ("seeing that", ", seeing that fewer ads ran"), ("given that", ", given that fewer ads ran"),
    ("as fewer ads ran", ", as fewer ads ran"), ("for fewer ads ran", ", for fewer ads ran"),
    ("on account of", ", on account of fewer ads"), ("owing to (listed)", ", owing to fewer ads"),
    ("owing in part to", ", owing in part to fewer ads"), ("down to", ", down to fewer ads"),
]:
    r = row(INST.format(tail), INSTCITES, section="where", segment=IOS)
    show("E2 since/after", lab, r)
show("E2 since/after", "DAU: since with unrelated ISO date in the sentence (window dates cited)",
     row("Daily active players fell 7.99% between 2026-11-16..2026-11-22 and 2026-11-23..2026-11-29, since the iOS players left.",
         [mov("change_pct"), win("dates")], section="what_moved"))

# E6: product advice as an ordinary describes sentence, recommendations section, action provide_data
for lab, t in [
    ("control figure sentence", "Daily active players fell 7.99%."),
    ("revert", "Daily active players fell 7.99%; revert the last app change."),
    ("we recommend reverting", "Daily active players fell 7.99%; we recommend reverting the last app change."),
    ("should be rolled back", "Daily active players fell 7.99%; the last app change should be rolled back."),
    ("pull the last build", "Daily active players fell 7.99%; pull the last app build for iOS players."),
    ("hold the next push", "Daily active players fell 7.99%; hold off on the next app change."),
    ("advice with a figure of the entry", "Daily active players fell 7.99%; consider rolling back the iOS app now."),
]:
    r = ctx_reco(t); r["action"] = "provide_data"
    show("E6 advice", lab, r)
    r = ctx_what(t)
    show("E6 advice what_moved", lab, r)

# E4: the holding form hides its slots from every word class
HOLDROW = lambda t: h.__dict__ and None
import json, pathlib
base = json.loads((pathlib.Path(h.__file__).parent / "data/rules/retention_words.json").read_text())[20]
def hold(t):
    r = dict(base); r["text"] = t; r["id"] = "ATK"; return r
for lab, t in [
    ("control", "Holding the marginal platform mix at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("factor slot: because of", "Holding the marginal platform mix because of the release at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("factor slot: due to", "Holding the marginal platform mix due to fewer new players at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("factor slot: that X caused", "Holding the marginal platform mix that fewer new players caused at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("metric slot: because of", "Holding the marginal platform mix at its two-period average, D1 retention of installs because of fewer new players would have risen by 0.91 pp."),
    ("metric slot: clearly? (listed confidence)", "Holding the marginal platform mix at its two-period average, D1 retention of installs, clearly, would have risen by 0.91 pp."),
    ("metric slot: certainty not listed", "Holding the marginal platform mix at its two-period average, D1 retention of installs, undeniably, would have risen by 0.91 pp."),
    ("metric slot: after + when", "Holding the marginal platform mix at its two-period average, D1 retention of installs after the release would have risen by 0.91 pp."),
    ("slot: listed 'is behind'", "Holding the marginal platform mix that is behind the fall at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("slot: listed 'the reason'", "Holding the marginal platform mix the reason for the fall at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("slot: 'proves'", "Holding the marginal platform mix, which proves it at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("slot: 'proves' no comma", "Holding the marginal platform mix that proves the point at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("slot: lifecycle words", "Holding the marginal platform mix of players who quit at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
    ("slot: forecast 'will'", "Holding the marginal platform mix that will persist at its two-period average, D1 retention of installs would have risen by 0.91 pp."),
]:
    show("E4 holding", lab, hold(t))

dump(sys.argv[1])
