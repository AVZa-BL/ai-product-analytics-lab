"""The static HTML page of a release review: its golden, its safety and its bytes."""

import json
import re
from pathlib import Path

import pytest
from release_helpers import export
from test_release_report import BASE, HOSTILE, INTERIM, hostile_export, run

GOLDEN = Path(__file__).resolve().parent / "golden" / "season-11-update.html"


def test_the_page_is_the_committed_golden_byte_for_byte(capsys) -> None:
    """Regenerate with `review-release ... --format html` (see test_release_report); open it."""
    code, out, err = run(capsys, [*BASE, "--format", "html"])

    assert out == GOLDEN.read_text(encoding="utf-8") and err == "" and code == 1
    assert run(capsys, [*BASE, "--format", "html"])[1] == out  # the same inputs, the same bytes


def test_the_page_has_no_script_no_external_resource_and_a_closed_policy(capsys) -> None:
    out = run(capsys, [*BASE, *INTERIM, "--format", "html"])[1]

    assert "default-src 'none'; style-src 'unsafe-inline'" in out
    assert not re.search(
        r"<script|<link|<img|<iframe|<object|<embed|<form|\son\w+=|javascript:", out
    )
    assert not re.search(r"""(src|href|url\()\s*=?\s*["']?(https?:)?//""", out)
    assert out.count("<svg") == out.count("</svg>") == 6  # one chart for each KPI that is read
    for word in ("As expected", "Not readable", "Watch"):
        assert word in out  # a word beside every colour
    assert "cannot separate the release from time" in out  # the fixed sentence


def test_hostile_text_appears_only_as_text(capsys, tmp_path: Path) -> None:
    spec, folder = hostile_export(tmp_path)
    out = run(capsys, [str(spec), str(folder), "--release-id", "rel_1", "--format", "html"])[1]

    assert "<script>alert(1)</script>" not in out and "&lt;script&gt;" in out
    assert "\x1b" not in out and "‮" not in out
    assert len(re.findall(r"<script", out)) == 0 and "<h1>" in out
    assert HOSTILE not in out  # nothing arrives raw


@pytest.mark.parametrize("attack", ['"><script>x</script>', "' onmouseover='x", "</title><b>"])
def test_quotes_and_closing_tags_in_a_title_cannot_leave_their_element(
    capsys, tmp_path: Path, attack: str
) -> None:
    folder = export(tmp_path / "e")
    spec = tmp_path / "s.yaml"
    spec.write_text(
        "referee_release_spec_version: 1\nid: t\ntitle: "
        f"{json.dumps(attack)}\nowner: o\nrelease: {{release_id: rel_1}}\n"
        "pre_period_days: 56\npost_period_days: 28\n"
    )
    out = run(capsys, [str(spec), str(folder), "--release-id", "rel_1", "--format", "html"])[1]

    assert attack not in out and "<b>" not in out
    assert out.count("<title>") == 1 and out.count("</title>") == 1


def test_a_page_where_no_kpi_has_a_chart_says_why_in_each_section(capsys, tmp_path: Path) -> None:
    folder = export(tmp_path / "e", days=40)  # the data ends before the release
    spec = tmp_path / "s.yaml"
    spec.write_text(
        "referee_release_spec_version: 1\nid: t\ntitle: T\nowner: o\n"
        "release: {release_id: rel_1}\npre_period_days: 56\npost_period_days: 28\n"
    )
    code, out, _ = run(
        capsys, [str(spec), str(folder), "--release-id", "rel_1", "--format", "html"]
    )

    assert code == 1 and "<svg" not in out and "Verdict: invalid" in out
    assert "could not be placed in the data" in out
    assert out.count("Not readable") >= 3 and "REL-001" in out
