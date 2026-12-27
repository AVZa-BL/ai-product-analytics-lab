"""The files of the Tiny Kingdoms case and the sets of them that the other tests are served.

Every figure of the case is read from seven files that a generator script writes, so the sum of
each file is pinned here: a lint fix, a Python change or a reformat that moves one byte of one file
moves the figures of every test that reads it. The sets (A, B, C and the day pair) are the inputs
the readers and the pipeline are tested on, so each is checked to hold the files its roles name.
"""

import hashlib
import subprocess
import sys
from pathlib import Path

import pytest

from tests.case_data import DAY_PAIR_FLAGS, case_files, edited, file_set

# The md5 sum of each file the generator writes for seed 44, the seed of the case.
SUMS = {
    "breakdown.csv": "12d8cbc24c030d96c4d0f8f0e64b95a8",
    "brief.md": "f8e42482d98fe16eee7efef0c3f85063",
    "changelog.csv": "3549d3595c829879b3857f05db09f8cf",
    "header.md": "3d3b68cbb3688d27e3e3da68359f332a",
    "players.csv": "d1349729fa45f51d284310b9ed180bb2",
    "retention.csv": "3e385243659fa6ccbafc4ee2eada207b",
    "retention6w.csv": "c53522baa00b19423dbc0020c3339d19",
}
# The files that depend on the seed; the other three are the same text for every seed.
SIMULATED = {"breakdown.csv", "players.csv", "retention.csv", "retention6w.csv"}
ROLES = {
    "header": "header.md",
    "brief": "brief.md",
    "breakdown": "breakdown.csv",
    "changelog": "changelog.csv",
}
SETS = {
    "A": ROLES,
    "B": ROLES | {"retention": "retention.csv", "players": "players.csv"},
    "C": ROLES | {"retention": "retention6w.csv"},
    "day_pair": ROLES | {"players": "players.csv"},
}


def md5_of(path):
    return hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest()


def test_the_generator_writes_the_seven_files_with_the_sums_of_the_case():
    folder = case_files()
    assert {path.name: md5_of(path) for path in folder.iterdir()} == SUMS
    assert case_files(44) == folder  # one run per process, however the seed is spelled


def test_another_seed_changes_the_simulated_files_and_nothing_else():
    case, other = case_files(), case_files(1)
    assert {name for name in SUMS if md5_of(case / name) != md5_of(other / name)} == SIMULATED
    assert file_set("A", seed=1)["breakdown"] == other / "breakdown.csv"


@pytest.mark.parametrize("name", SETS)
def test_a_file_set_holds_the_files_its_roles_name(name):
    assert {role: path.name for role, path in file_set(name).items()} == SETS[name]


def test_the_day_pair_hands_the_windows_of_its_header_to_the_flags():
    case = (case_files() / "header.md").read_text()
    windows = ["current: 2026-11-23..2026-11-29\n", "base: 2026-11-16..2026-11-22\n"]
    pair = case.replace(windows[0], "").replace(windows[1], "")
    pair = pair.replace("basis: week_over_week", "basis: day_vs_week_earlier")
    assert file_set("day_pair")["header"].read_text() == pair
    assert [window.strip().split("..")[1] for window in windows] == list(DAY_PAIR_FLAGS.values())


def test_an_edit_rewrites_one_file_and_leaves_the_case_as_it_was(tmp_path):
    files = file_set("A")
    before = files["breakdown"].read_bytes()
    changed = edited(files, "breakdown", str.upper, tmp_path)
    assert changed == {**files, "breakdown": tmp_path / "breakdown.csv"}
    assert changed["breakdown"].read_bytes() == before.upper()
    assert files["breakdown"].read_bytes() == before
    assert list(tmp_path.iterdir()) == [changed["breakdown"]]


def test_the_folders_are_removed_when_the_process_ends():
    code = (
        "from tests.case_data import _temporary_folder\n"
        "folder = _temporary_folder()\n"
        "print(folder.is_dir(), folder)"
    )
    run = subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).parent.parent,
        capture_output=True,
        text=True,
        check=True,
    )
    existed, _, folder = run.stdout.strip().partition(" ")
    assert existed == "True"
    assert not Path(folder).exists()
