from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
# Built from parts so that this file does not contain the words it forbids.
FORBIDDEN = ("analytics" + "_lab", "analytics" + "-lab")


def test_project_never_mentions_the_lab():
    files = [
        PROJECT / "pyproject.toml",
        *PROJECT.glob("src/**/*.py"),
        *PROJECT.glob("tests/**/*.py"),
    ]
    hits = [
        f"{path.relative_to(PROJECT)}: {word}"
        for path in files
        for word in FORBIDDEN
        if word in path.read_text(encoding="utf-8")
    ]
    assert hits == []
