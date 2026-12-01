"""The release report, its text and memo, and the `review-release` command.

The goldens are the command's exact output on the committed lab export; regenerate one after a
change you meant to make, and read the diff before keeping it:

    python -m referee review-release examples/season-11-update.yaml \\
        tests/data/live_strategy_release_1000 --release-id config_002 --format json \\
        > tests/golden/season-11-update.json

(`--format memo` to `.md`, no format to `.txt`, and `--as-of 2026-04-30T00:00:00Z --format memo`
to `season-11-update-interim.md`.)
"""

import json
import re
from pathlib import Path

import pytest
from release_helpers import export

from referee import markdown
from referee.cli import main
from referee.release_report import CAVEAT, _rounded

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "examples" / "season-11-update.yaml"
DATA = ROOT / "tests" / "data" / "live_strategy_release_1000"
GOLDEN = ROOT / "tests" / "golden"
BASE = [str(SPEC), str(DATA), "--release-id", "config_002"]
INTERIM = ["--as-of", "2026-04-30T00:00:00Z"]


def run(capsys, args: list[str]) -> tuple[int, str, str]:
    code = main(["review-release", *args])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


@pytest.mark.parametrize(
    ("flags", "golden"),
    [
        (["--format", "json"], "season-11-update.json"),
        ([], "season-11-update.txt"),
        (["--format", "memo"], "season-11-update.md"),
        ([*INTERIM, "--format", "memo"], "season-11-update-interim.md"),
    ],
)
def test_the_output_is_the_committed_golden_byte_for_byte(capsys, flags, golden) -> None:
    code, out, err = run(capsys, [*BASE, *flags])

    assert out == (GOLDEN / golden).read_text(encoding="utf-8") and err == ""
    assert code == (0 if flags[:2] == INTERIM else 1)  # breach exits 1; the interim look is watch


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (0.23163565643456435, "0.231635656435"),  # p_value on Linux, and ...444 on macOS (CI)
        (0.23163565643456444, "0.231635656435"),
        (0.046296296296296294, "0.0462962962963"),  # per_week on Linux, and ...63 on macOS (CI)
        (0.0462962962962963, "0.0462962962963"),
        (-2.0556203828734536, "-2.05562038287"),  # a last-digit move that crosses no boundary
        (1234567890123.0, "1234567890120.0"),  # the 13th digit goes
        (123456789012.0, "123456789012.0"),  # a count of 12 digits is kept whole
        (0.9, "0.9"),
        (1e-20, "1e-20"),
        ({"a": [0.1 + 0.2, 3, True, None, "x"]}, '{"a": [0.3, 3, true, null, "x"]}'),
    ],
)
def test_floats_are_written_to_12_significant_digits_so_platforms_agree(value, text) -> None:
    assert json.dumps(_rounded(value)) == text


def test_the_same_inputs_give_the_same_bytes_and_none_of_the_host(capsys) -> None:
    first = run(capsys, [*BASE, "--format", "json"])[1]
    second = run(capsys, [*BASE, "--format", "json"])[1]

    assert first == second
    report = json.loads(first)
    assert report["kind"] == "release" and report["report_version"] == 1
    assert "/home" not in first and "/tmp" not in first and str(ROOT) not in first


def test_the_report_carries_the_fingerprints_the_hashes_and_the_constants(capsys) -> None:
    report = json.loads(run(capsys, [*BASE, "--format", "json"])[1])

    assert re.fullmatch(r"[0-9a-f]{64}", report["spec"]["sha256"])
    assert set(report["export"]["files"]) == {
        "kpi_catalogue.yaml",
        "kpi_daily.csv",
        "release_calendar.csv",
    }
    assert report["release"]["day0"] == "2026-04-01" and report["verdict"] == "breach"
    assert report["blocking_groups"] == {"data": [], "harm": ["REL-011"]}
    assert report["constants"]["persistence"] == {"m": 5, "n": 7}
    assert report["rules_run"] == sorted(report["rules_run"]) and "REL-011" in report["rules_run"]
    assert "d7_retention" in {k["kpi"] for k in report["kpis"] if k["state"] == "breach"}


@pytest.mark.parametrize("flags", [["--format", "json"], [], ["--format", "memo"]])
def test_every_format_says_what_a_before_after_comparison_cannot_do(capsys, flags) -> None:
    out = run(capsys, [*BASE, *flags])[1]
    flat = " ".join(out.split())
    assert " ".join(CAVEAT.split()) in flat
    assert flat.count("caused") == flat.count("not what caused it")  # nothing is said to be caused


# --- The command --------------------------------------------------------------------------------


def test_without_a_release_id_the_calendar_is_listed_and_nothing_is_reviewed(capsys) -> None:
    code, out, err = run(capsys, [str(SPEC), str(DATA)])

    assert (code, out) == (2, "")
    assert "--release-id is required" in err and "config_002" in err and "live_event_001" in err


def test_a_release_the_spec_does_not_register_is_refused(capsys) -> None:
    code, out, err = run(capsys, [str(SPEC), str(DATA), "--release-id", "config_003"])

    assert code == 2 and out == "" and "registers ('config_002')" in err


@pytest.mark.parametrize("bad", ["2026-04-30", "2026-04-30T00:00:00", "yesterday"])
def test_a_time_that_is_not_a_utc_instant_is_refused(capsys, bad: str) -> None:
    code, out, err = run(capsys, [*BASE, "--as-of", bad])

    assert (code, out) == (2, "") and err.startswith("referee: error: --as-of ")


def test_a_spec_or_an_export_that_cannot_be_read_is_status_two_with_every_problem(
    capsys, tmp_path: Path
) -> None:
    spec = tmp_path / "spec.yaml"
    spec.write_text("id: x\npre_period_days: 7\n")
    code, out, err = run(capsys, [str(spec), str(DATA), "--release-id", "x"])
    assert (code, out) == (2, "") and "is not a valid release spec" in err and "  - " in err

    folder = export(tmp_path / "bad")
    (folder / "kpi_daily.csv").write_text("metric_date,kpi_id\n2026-01-01,dau\n")
    code, out, err = run(capsys, [str(SPEC), str(folder), "--release-id", "config_002"])
    assert (code, out) == (2, "") and "the release export has" in err

    code, _, err = run(capsys, [str(tmp_path / "nowhere.yaml"), str(DATA)])
    assert code == 2 and "nowhere.yaml" in err


@pytest.mark.parametrize(
    ("release_id", "verdict", "status"),
    [("elsewhere", "invalid", 1), ("rel_1", "clear", 0)],
)
def test_the_exit_status_follows_the_verdict(
    capsys, tmp_path: Path, release_id: str, verdict: str, status: int
) -> None:
    folder = export(tmp_path / "e")
    spec = tmp_path / "s.yaml"
    spec.write_text(
        "referee_release_spec_version: 1\nid: t\ntitle: T\nowner: o\n"
        f"release: {{release_id: {release_id}}}\npre_period_days: 56\npost_period_days: 28\n"
    )
    code, out, _ = run(
        capsys, [str(spec), str(folder), "--release-id", release_id, "--format", "json"]
    )

    assert (json.loads(out)["verdict"], code) == (verdict, status)


# --- Text safety: nothing from a spec or an export can act on a terminal or a page -------------


HOSTILE = "x\x1b[2J\x07‮\n# Injected heading\n- item `tick` <script>alert(1)</script> | cell"


def hostile_export(tmp_path: Path) -> tuple[Path, Path]:
    folder = export(tmp_path / "e")
    catalogue = (folder / "kpi_catalogue.yaml").read_text()
    (folder / "kpi_catalogue.yaml").write_text(
        catalogue.replace("title: DAU", f"title: {HOSTILE!r}")
    )
    calendar = (
        (folder / "release_calendar.csv").read_text().replace("The release", '"' + HOSTILE + '"')
    )
    (folder / "release_calendar.csv").write_text(calendar)
    spec = tmp_path / "s.yaml"
    spec.write_text(
        "referee_release_spec_version: 1\nid: t\n"
        f"title: {json.dumps('T ' + HOSTILE)}\nowner: o\nrelease: {{release_id: rel_1}}\n"
        "pre_period_days: 56\npost_period_days: 28\n"
        "guardrails: [{kpi: dau, tolerance_relative: 0.05}]\n"
    )
    return spec, folder


def test_hostile_text_is_inert_in_the_text_report(capsys, tmp_path: Path) -> None:
    spec, folder = hostile_export(tmp_path)
    out = run(capsys, [str(spec), str(folder), "--release-id", "rel_1"])[1]

    assert "\x1b" not in out and "\x07" not in out and "‮" not in out
    assert not [line for line in out.splitlines() if line.startswith(("# ", "- item"))]
    assert "Injected heading" in out  # shown, on the line that holds it


def test_hostile_text_is_inert_in_the_memo(capsys, tmp_path: Path) -> None:
    spec, folder = hostile_export(tmp_path)
    out = run(capsys, [str(spec), str(folder), "--release-id", "rel_1", "--format", "memo"])[1]

    headings = [line for line in out.splitlines() if line.startswith("#")]
    assert headings[1:] == [
        "## Decision",
        "## Observed facts",
        "## Assumptions and uncertainty",
        "## Data-quality qualification",
        "## Reproducibility",
    ]
    assert headings[0].startswith("# Decision memo: `")
    assert "<script>" in out and not [ln for ln in out.splitlines() if ln.startswith("<script")]
    assert "\x1b" not in out and "‮" not in out


@pytest.mark.parametrize(
    ("value", "span"),
    [("a", "`a`"), ("a`b", "``a`b``"), ("`", "`` ` ``"), ("# h", "`# h`")],
)
def test_the_markdown_helpers_moved_out_of_the_results_report_are_the_same(value, span) -> None:
    """`referee.report` imports these under their old names; its tests pin them there."""
    assert markdown.code(value) == span
    assert markdown.text("a|b") == "a\\|b" and markdown.text("variant_b") == "variant_b"


def test_a_clear_review_says_in_the_memo_that_no_data_quality_rule_fired(
    capsys, tmp_path: Path
) -> None:
    folder = export(tmp_path / "e")
    spec = tmp_path / "s.yaml"
    spec.write_text(
        "referee_release_spec_version: 1\nid: t\ntitle: T\nowner: o\n"
        "release: {release_id: rel_1}\npre_period_days: 56\npost_period_days: 28\n"
    )
    code, out, _ = run(
        capsys, [str(spec), str(folder), "--release-id", "rel_1", "--format", "memo"]
    )

    assert code == 0 and "- No data-quality rule fired." in out
    assert "Verdict: **clear**" in out and "## Data-quality qualification" in out


def test_an_invalid_review_has_a_text_report_and_a_memo_without_windows(
    capsys, tmp_path: Path
) -> None:
    """A release the data cannot place has no windows and no read KPI: both renderers still work
    and say why, and the memo's data-quality section lists the rule that blocked."""
    folder = export(tmp_path / "e", days=40)  # the data ends before the release
    spec = tmp_path / "s.yaml"
    spec.write_text(
        "referee_release_spec_version: 1\nid: t\ntitle: T\nowner: o\n"
        "release: {release_id: rel_1}\npre_period_days: 56\npost_period_days: 28\n"
    )
    code, text, _ = run(capsys, [str(spec), str(folder), "--release-id", "rel_1"])
    _, memo, _ = run(capsys, [str(spec), str(folder), "--release-id", "rel_1", "--format", "memo"])

    assert code == 1 and "Verdict: INVALID" in text and "REL-001" in text
    assert "not placed in the data: see REL-001" in text
    assert "Verdict: **invalid**" in memo and "not_readable" in memo
    assert "- REL-001: The release cannot be placed in the data" in memo
