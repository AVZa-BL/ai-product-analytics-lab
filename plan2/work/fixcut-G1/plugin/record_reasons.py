"""Scratch pytest plugin: record the text of every sentence that verify_reasons._reason reads."""
import json
import os

import analyst_iv_diagnose.verify_reasons as vr

_seen: dict[str, set] = {}
_original = vr._reason


def _spy(sentence, log):
    _seen.setdefault(os.environ.get("PYTEST_CURRENT_TEST", "?").split(" ")[0], set()).add(
        (sentence.section, sentence.kind, sentence.action, sentence.text)
    )
    return _original(sentence, log)


vr._reason = _spy


def pytest_sessionfinish(session, exitstatus):
    out = os.environ["RECORD_OUT"]
    rows = [
        {"test": t, "section": s, "kind": k, "action": a, "text": x}
        for t, v in _seen.items()
        for (s, k, a, x) in sorted(v, key=str)
    ]
    with open(out, "w") as f:
        json.dump(rows, f, indent=1)
