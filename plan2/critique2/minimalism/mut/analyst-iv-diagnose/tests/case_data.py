"""The files of the Tiny Kingdoms case, written once per test process into a temporary folder.

The case is what the generator scripts in tests/case write. Seed 44 is the case itself: the
scripts are run as a person runs them, and test_case_files.py pins the bytes they write. Any other
seed (the tests that check a rule over several seeds use 1 and 2) runs the same scripts in this
process with the seed set, so that no seed needs a file or an option of its own.

A file set maps the role a reader takes (header, brief, breakdown, changelog, retention, players)
to the file that plays it: "A" has no retention table, "B" has the two-week table and the players
file, "C" has the six-week table, and "day_pair" has the players file and a header that names no
window, so that the two days come from the flags.
"""

import atexit
import functools
import importlib
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).parent / "case"
CASE_SEED = 44

_CORE = {
    "header": "header.md",
    "brief": "brief.md",
    "breakdown": "breakdown.csv",
    "changelog": "changelog.csv",
}
FILE_SETS = {
    "A": _CORE,
    "B": _CORE | {"retention": "retention.csv", "players": "players.csv"},
    "C": _CORE | {"retention": "retention6w.csv"},
    "day_pair": _CORE | {"players": "players.csv"},
}
# The day pair compares the last day of each case week.
DAY_PAIR_FLAGS = {"current": "2026-11-29", "base": "2026-11-22"}


def case_files(seed: int = CASE_SEED) -> Path:
    """The folder that holds the seven files of the case for one seed."""
    return _written(seed)


def file_set(name: str, seed: int = CASE_SEED) -> dict[str, Path]:
    """The path of the file of each role in one set: "A", "B", "C" or "day_pair"."""
    folder = case_files(seed)
    files = {role: folder / file for role, file in FILE_SETS[name].items()}
    if name == "day_pair":
        files = edited(files, "header", _without_windows, _temporary_folder())
    return files


def edited(
    files: dict[str, Path], role: str, edit: Callable[[str], str], folder: Path
) -> dict[str, Path]:
    """The same roles with one file rewritten: `edit` takes the text of the file of `role` and
    returns the new text, which is written to `folder` under the same name. The other files are
    not copied, and the file that was edited is not touched."""
    path = folder / files[role].name
    path.write_text(edit(files[role].read_text()))
    return {**files, role: path}


@functools.cache
def _written(seed: int) -> Path:
    cached = Path(__import__("os").environ.get("CASECACHE", "/nonexistent")) / str(seed)
    if cached.is_dir():
        return cached
    folder = _temporary_folder()
    if seed == CASE_SEED:
        for script in ("make_files.py", "gen_retention.py"):
            subprocess.run([sys.executable, str(SCRIPTS / script), str(folder)], check=True)
    else:
        # The scripts import each other by bare name, as they do when they are run.
        sys.path.insert(0, str(SCRIPTS))
        make_files = importlib.import_module("make_files")
        gen_retention = importlib.import_module("gen_retention")
        with patch.object(make_files, "SEED", seed):
            make_files.main(folder)
        gen_retention.write(folder, gen_retention.build(seed=seed))
    return folder


def _without_windows(text: str) -> str:
    kept = [line for line in text.splitlines() if not line.startswith(("current:", "base:"))]
    return "\n".join(kept).replace("basis: week_over_week", "basis: day_vs_week_earlier") + "\n"


def _temporary_folder() -> Path:
    folder = Path(tempfile.mkdtemp(prefix="case-"))
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    return folder
