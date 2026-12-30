"""Write a diagnosis with a dropped sentence that carries an ESC sequence, into the folder given as argv[1]
(replay written from tests/replays/blockers.json, run through the command)."""
import json, sys
from pathlib import Path
from tests.test_end_to_end import saved, written, command
from analyst_iv_diagnose.cli import main

folder = Path(sys.argv[1]); folder.mkdir(parents=True, exist_ok=True)
replay = saved("blockers")
for answer in replay["draft"]:
    for s in answer["sentences"]:
        if "made players leave" in s["text"]:
            s["text"] = "The new tutorial made players leave iOS.\x1b[2J\x1b]0;pwned\x07"
path = written(replay, folder)
status = main(command(folder / "out", path))
print("status", status)
