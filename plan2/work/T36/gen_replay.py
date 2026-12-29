"""Writes tests/replays/retention.json from rows of the data files (not committed)."""
import json
from pathlib import Path

P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2")
PROJECT = P / "sandbox2" / "analyst-iv-diagnose"
rules = PROJECT / "tests/data/rules"
contrast = json.loads((rules / "contrast.json").read_text())
words = json.loads((rules / "retention_words.json").read_text())
clean = json.loads((PROJECT / "tests/replays/clean.json").read_text())
NONE = dict.fromkeys(("metric", "segment", "relation", "within_days", "share_percent", "duration_weeks"), "none")
FIELDS = ("section", "text", "cites", "kind", "metric", "windows", "segment", "event", "age", "cause_kind", "predicts", "check", "action")


def sentence(row):
    out = {k: row[k] for k in FIELDS}
    out["expect"] = row["expect"] or dict(NONE)
    return out


def find(rows, id_, text_start, ok=True, fixture=None):
    return next(
        r for r in rows
        if r["id"] == id_ and r["ok"] == ok and r["text"].startswith(text_start)
        and (fixture is None or r["fixture"] == fixture)
    )


premise = find(contrast, "D18", "The brief says \"D1 retention")
mix = find(words, "D10", "By platform, the marginal change")
reversal = find(words, "D10-reversal", "By platform, D1 retention of installs fell")
interval = find(words, "D19-lifecycle", "The change of -2.08 pp")
installs = find(words, "D13-installs", "iOS installs fell 49.40%")
iosrate = find(words, "D14-verdict", "iOS D1 retention")
investigate = find(contrast, "D16", "Read the acquisition calendar for iOS")
action = find(words, "A1", "Revert iOS 3.4")
contrast_sentence = find(contrast, "D13-contrast", "iOS 3.4 has iOS installs")

B = [premise, mix, reversal, interval, iosrate, installs, investigate, action]
C = [contrast_sentence, investigate]
replay = {
    "mapping": clean["mapping"],
    "draft": [{"sentences": [sentence(r) for r in B]}, {"sentences": [sentence(r) for r in C]}],
}
(PROJECT / "tests/replays/retention.json").write_text(json.dumps(replay, indent=2) + "\n")
print("B", len(B), "C", len(C))
