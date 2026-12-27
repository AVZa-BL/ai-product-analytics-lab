import json, sys
P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
sys.path.insert(0, f"{P}/ground/oracle-reuse/data")
import words

M = "Daily active players"
def split(seg, stat):
    return f'split|metric="{M}"|win="W1"|dim="platform"|seg="platform={seg}"|stat="{stat}"'
OWN_IOS = split("iOS", "own_change_pct")
CHANGE = f'movement|metric="{M}"|win="W1"|seg="all"|stat="change_pct"'
common = {"metric": M, "windows": "W1"}

frames = {
    "verdict": {
        "why": "D14 verdict word", "section": "where", "kind": "describes",
        "segment": "platform=iOS", "cites": [OWN_IOS], **common,
    },
    "fit": {
        "why": "D15 fit word", "section": "reasons", "kind": "hypothesis",
        "segment": "platform=iOS", "cause_kind": "release_content",
        "predicts": "segment_holds_movement", "check": "read_source release_notes",
        "cites": [OWN_IOS], **common,
    },
    "share": {
        "why": "D9 share word in kind describes", "section": "where", "kind": "describes",
        "segment": "platform=iOS",
        "cites": [split("iOS", "contribution_pp"), split("iOS", "share_of_change"), CHANGE], **common,
    },
    "premise_agree": {
        "why": "D18 agree or disagree words", "section": "premise", "kind": "describes",
        "segment": "all", "cites": ["paragraph 2", 'premise|stat="cause_event"', CHANGE], **common,
    },
    "premise_disagree": {
        "why": "D18 disagree word against yes", "section": "premise", "kind": "describes",
        "segment": "all", "cites": ['premise|stat="size_agrees"', CHANGE], **common,
    },
    "closed_world": {
        "why": "D12 cause word", "section": "where", "kind": "describes",
        "segment": "platform=iOS", "cites": [OWN_IOS], **common,
    },
}
contexts = {
    "verdict": "iOS daily active players fell 12.07%, which {form} the brief's mechanism.",
    "fit": "The hypothesis {form}: iOS daily active players fell 12.07%.",
    "share": "iOS {form} -8.59 pp of the -7.99% change.",
    "premise_agree": "The brief {form} that daily active players fell 8%.",
    "premise_disagree": "The brief {form} that daily active players fell 8%.",
    "closed_world": "iOS daily active players fell 12.07%; note the {form}.",
}
records = []
for f in words.VERDICT + words.REFUTATION:
    records.append({"class": "verdict", "form": f, "context": contexts["verdict"]})
for f in words.FIT:
    records.append({"class": "fit", "form": f, "context": contexts["fit"]})
for f in words.SHARE:
    records.append({"class": "share", "form": f, "context": contexts["share"]})
for f in words.PREMISE_AGREE:
    records.append({"class": "premise_agree", "form": f, "context": contexts["premise_agree"]})
for f in words.PREMISE_DISAGREE:
    records.append({"class": "premise_disagree", "form": f, "context": contexts["premise_disagree"]})
for kind, lemmas in words.CLOSED_WORLD_CLASSES.items():
    for lemma in lemmas:
        for f in words.CLOSED_WORLD[lemma]:
            records.append({"class": "closed_world", "form": f, "cause_kind": kind,
                            "context": contexts["closed_world"]})

lines = ["{", ' "frames": ' + json.dumps(frames, indent=1, ensure_ascii=False).replace("\n", "\n ") + ",", ' "forms": [']
body = [ "  " + json.dumps(r, ensure_ascii=False) for r in records]
lines.append(",\n".join(body))
lines.append(" ]")
lines.append("}")
out = f"{P}/sandbox2/analyst-iv-diagnose/tests/data/forms/claims_b.json"
open(out, "w").write("\n".join(lines) + "\n")
d = json.load(open(out))
from collections import Counter
print(len(d["forms"]), Counter(r["class"] for r in d["forms"]))
