"""Scratch: write tests/replays/clean.json (one line per sentence)."""
import json, sys

MOVE = 'movement|metric="Daily active players"|win="W1"|seg="all"|stat="'
def mv(stat): return MOVE + stat + '"'
def split(dim, seg, stat, win="W1"): return f'split|metric="Daily active players"|win="{win}"|dim="{dim}"|seg="{seg}"|stat="{stat}"'
def rng(stat, win="W1"): return f'range|metric="Daily active players"|win="{win}"|seg="all"|stat="{stat}"'
def par(name, stat="value"): return f'parameters|name="{name}"|stat="{stat}"'
LOOKS = 'looks|stat="m"'
def prem(stat): return f'premise|stat="{stat}"'
PARA = "paragraph 2"
NONE_EXPECT = dict.fromkeys(("metric","segment","relation","within_days","share_percent","duration_weeks"), "none")

def s(section, kind, text, cites, *, segment="all", windows="W1", check="none", action="none", cause_kind="none", predicts="none", expect=None):
    return {"section": section, "text": text, "cites": cites, "kind": kind, "metric": "Daily active players", "windows": windows,
            "segment": segment, "event": "none", "age": "none", "cause_kind": cause_kind, "predicts": predicts, "check": check,
            "expect": expect or NONE_EXPECT, "action": action}

def dump(data):
    out = ["{"]
    keys = list(data)
    for i, key in enumerate(keys):
        comma = "," if i < len(keys) - 1 else ""
        out.append(f' "{key}": [')
        items = data[key]
        for j, item in enumerate(items):
            c2 = "," if j < len(items) - 1 else ""
            if "sentences" in item:
                out.append('  {"sentences": [')
                ss = item["sentences"]
                for k, sentence in enumerate(ss):
                    out.append("   " + json.dumps(sentence) + ("," if k < len(ss) - 1 else ""))
                out.append("  ]}" + c2)
            else:
                out.append("  " + json.dumps(item) + c2)
        out.append(" ]" + comma)
    out.append("}")
    return "\n".join(out) + "\n"

MAPPING = {"size_quote": "fell 8% week over week", "direction_quote": "fell 8% week over week", "segment_quote": "iOS looks worst",
           "cause_quote": "the new tutorial that shipped in iOS 3.4 caused it", "other_metric_quote": "D1 retention also looks down"}

CLEAN = [
 s("premise", "describes", 'The brief says "fell 8% week over week"; the computed change is -7.99%, which agrees with the brief\'s 8% at its rounding.', [PARA, prem("size_agrees"), mv("change_pct")]),
 s("premise", "describes", 'The brief says "iOS looks worst"; iOS ranks 1 among the platforms by the size of its change.', [PARA, split("platform","platform=iOS","rank")], segment="platform=iOS"),
 s("premise", "describes", 'The brief says "the new tutorial that shipped in iOS 3.4 caused it"; this report treats that as a hypothesis, not a finding.', [PARA, prem("cause_event")]),
 s("what_moved", "describes", "Daily active players fell 7.99% from 5,688.7 to 5,234.4.", [mv("change_pct"), mv("base"), mv("current")]),
 s("range", "describes", "The change of -7.99% is larger than all 12 earlier changes, measured from the median of the 12 and this change, 0.49%; the smallest p this check can give with 12 earlier changes is 0.0769.", [rng("current"), rng("n"), rng("median"), rng("p_min"), LOOKS]),
 s("range", "describes", "The change of the base window, 0.14%, is within the range of the 11 earlier changes; the smallest p this check can give with 11 earlier changes is 0.0833.", [rng("current","W0"), rng("n","W0"), rng("p_min","W0"), LOOKS], windows="W0"),
 s("where", "describes", "iOS fell 12.07%.", [split("platform","platform=iOS","own_change_pct")], segment="platform=iOS"),
 s("where", "accounts", "iOS accounts for -8.59 pp of the -7.99% change.", [split("platform","platform=iOS","contribution_pp"), split("platform","platform=iOS","share_of_change"), mv("change_pct")], segment="platform=iOS"),
 s("where", "describes", "iOS fell 11.54% in the US.", [split("(crossed)","platform=iOS;country=US","own_change_pct")], segment="platform=iOS;country=US"),
 s("where", "accounts", "The fall is concentrated in iOS, which holds 107.5% of the net change.", [split("platform","platform=iOS","share_of_change"), split("platform","platform=iOS","share_base")], segment="platform=iOS"),
 s("where", "describes", "iOS is the only platform that fell.", [split("platform","platform=iOS","own_change_pct"), split("platform","platform=Android","own_change_pct")], segment="platform=iOS"),
 s("conclusions", "describes", "Daily active players changed by -7.99% week over week.", [mv("change_pct")]),
 s("recommendations", "describes", "A 5% level needs 19 earlier changes and there are 12.", [par("p_reference"), rng("five_percent_n"), rng("n")], action="provide_data"),
 s("recommendations", "describes", "Split the change by country: the US fell 9.79%.", [split("country","country=US","own_change_pct")], segment="country=US", check="split_by country", action="investigate"),
]

if __name__ == "__main__":
    out = sys.argv[1]
    open(out, "w").write(dump({"mapping": [MAPPING], "draft": [{"sentences": CLEAN}]}))
