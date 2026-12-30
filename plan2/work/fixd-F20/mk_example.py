import json, sys
from pathlib import Path
out = Path(sys.argv[1])
def answer(sentences):
    return json.dumps({"sentences": [{"text": t} for t in sentences]})
texts = ["Daily active players fell 7.99% from 5,688.7 to 5,234.4.", "Daily active players will keep falling.", "iOS accounts for -8.59 pp of the -7.99% change."]
d6 = "[D6] S2: forecast ('will') is refused: write what the data shows up to its last day"
d5 = "[D5] S3: declared segment not carried: no cited entry is of platform=iOS; cite an entry of that segment"
report = {
    "status": "trimmed",
    "attempts": [
        {"stage": "mapping", "attempts": [{"answer": "{}", "problems": ["[SCHEMA] answer: example"]}, {"answer": "{}", "problems": []}]},
        {"stage": "draft", "attempts": [
            {"answer": answer(texts), "problems": [d5, d6]},
            {"answer": answer(texts), "problems": [d5, d6]}]},
    ],
    "sentences": [{"id": "S1"}, {"id": "S4"}],
    "dropped": [{"id": "S2", "section": "what_moved", "problems": [{"code": "D6"}]},
                {"id": "S3", "section": "where", "problems": [{"code": "D5"}]}],
}
(out / "diagnosis.json").write_text(json.dumps(report), encoding="utf-8")
