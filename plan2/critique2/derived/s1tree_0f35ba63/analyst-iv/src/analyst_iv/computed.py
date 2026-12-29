"""What of Referee's output may be cited: one frozen, append-only table of entries.

Referee prints its effect table whatever the verdict and repeats the difference and its interval in
the evidence of several findings (RES-007, 008, 012 and 013; RES-004 holds the arms' means and the
harm estimates). The bridge hands all of it over unredacted; this module is where it is withheld,
by two rules that are closed by default:

* The effect table gives entries only when the verdict is clear or caution. The verdict decides and
  `effect.readable` does not: with the allocation set to the shares observed, Referee reads the
  effect although RES-002 makes the verdict invalid. A word that is none of Referee's verdicts is
  treated as invalid, as the gates do.
* The evidence of a finding is never copied. `_evidence` names, per rule, the counts and shares
  that describe the sample (who is short of the registered size, who was first exposed after a
  purchase, who saw which version of an arm); a rule it does not name adds its finding and nothing
  else, under every verdict. What estimates an effect or a harm is out for every verdict.

The table of computed_facts, in order; a new group is only ever added at the end, because replays
cite ids: players assigned and analysed per arm; the sample ratio check; the power plan; the
guardrail counts; Referee's summary lines; the findings of the design review and then of the
results review, each followed by what `_evidence` allows; the effect rows. An entry's `text` is the
number only, written with Referee's own digits (6 decimals for an estimate, 4 for a chi-square and
for a share Referee rounded to 4, 2 for an expected count, six significant digits for a p value, as
its text report prints them) and its `value` is the number the text writes. A p value that is
exactly 0.0 is an underflow and says so in its label. The units are those of `vocab.UNITS`.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from typing import Any

from analyst_iv.ledger import Fact
from analyst_iv.referee_bridge import (
    AdjustedView,
    CountsRun,
    EffectRow,
    FindingView,
    GuardrailView,
    PowerView,
    RefereeRun,
    SrmView,
)
from analyst_iv.vocab import Unit

SOURCE_RESULTS = "Referee results review"
SOURCE_DESIGN = "Referee design review"
SOURCE_STATISTICS = "Referee statistics (recomputed)"
SOURCE_COUNTS = "Referee statistics (counts)"
COMPUTED_SOURCES = (SOURCE_RESULTS, SOURCE_DESIGN, SOURCE_STATISTICS, SOURCE_COUNTS)

P_FLOOR = "1e-300"  # a p value that underflows to 0.0 is below about this, and the report says so
_UNDERFLOW = f", underflowed (the true value is below about {P_FLOOR})"
# The amounts of a continuous metric are money only when its name says which currency they are in.
_CURRENCY = re.compile(r"(?<![a-z])(?:usd|eur|gbp)(?![a-z])", re.IGNORECASE)
_GUARDRAIL_COUNTS = (
    ("tests", "guardrail comparisons"),
    ("breach_shown", "guardrail comparisons with a breach shown"),
    ("breach_possible", "guardrail comparisons with a breach possible"),
    ("within_tolerance", "guardrail comparisons within the tolerance"),
    ("not_evaluated", "guardrail comparisons not evaluated"),
    (
        "not_verified",
        "guardrail comparisons within the tolerance, interval reaches beyond it (not verified)",
    ),
)


def _fact(source: str, where: str, label: str, text: str, unit: Unit | None = None) -> Fact:
    """A number: `value` is the one `text` writes, so an entry holds no digit its text hides."""
    value = float(text)
    return Fact(
        label=label,
        text=text,
        file=source,
        location=where,
        trust="computed",
        value=value,
        unit=unit,
    )


def _words(source: str, where: str, label: str, text: str) -> Fact:
    """What Referee says in words (a finding's title, a summary line, why there is no estimate)."""
    return Fact(label=label, text=text, file=source, location=where, trust="computed")


def _p_value(source: str, where: str, label: str, p_value: float) -> Fact:
    """Six significant digits, as Referee's text report prints a p value; 0.0 is an underflow."""
    if p_value == 0.0:
        return _fact(source, where, label + _UNDERFLOW, "0")
    return _fact(source, where, label, f"{p_value:.6g}")


def computed_facts(run: RefereeRun) -> tuple[Fact, ...]:
    """Return the computed facts in the table's fixed order (new rows are only ever appended).

    No effect-like number (difference, interval ends, relative difference, per-arm means, cohort,
    week or harm estimates) is returned when run.verdict is "invalid", from the effect table or
    from any finding's evidence. Findings give an allow-listed set of evidence paths, never a dump.
    """
    srm = run.statistics.srm
    facts = [
        *_population(run),
        *_sample_ratio(
            srm, SOURCE_STATISTICS, "statistics.srm", "players", {a: a for a in srm.expected}
        ),
        *_power(run.statistics.power),
        *_guardrails(run.statistics.guardrails),
        *_summary_lines(run.summary_lines),
        *_findings(run.findings),
    ]
    if run.verdict in ("clear", "caution"):  # any other word is closed, as the gates close it
        facts += _effect(run)
    return tuple(facts)


def _population(run: RefereeRun) -> Iterator[Fact]:
    for what, players in (
        ("assigned", run.population.assigned),
        ("analysed", run.population.analysed),
    ):
        for arm, number in players.items():
            where, label = f"population.{what}.{arm}", f"players {what}, {arm}"
            yield _fact(SOURCE_RESULTS, where, label, str(number))


def _sample_ratio(
    srm: SrmView, source: str, where: str, units: str, arms: Mapping[str, str]
) -> Iterator[Fact]:
    """The sample ratio check; `arms` maps the key a location uses to the arm's name in `srm`."""
    for key, name in arms.items():
        label = f"sample ratio check: expected {units}, {name}"
        yield _fact(source, f"{where}.expected.{key}", label, f"{srm.expected[name]:.2f}")
    label = "sample ratio check: chi-square"
    yield _fact(source, f"{where}.chi_square", label, f"{srm.chi_square:.4f}")
    label = "sample ratio check: degrees of freedom"
    yield _fact(source, f"{where}.degrees_of_freedom", label, str(srm.degrees_of_freedom))
    yield _p_value(source, f"{where}.p_value", "sample ratio check: p value", srm.p_value)


def _power(power: PowerView | None) -> Iterator[Fact]:
    if power is None:
        return
    where = "statistics.power"
    for arm, number in power.required_per_arm.items():
        label = f"players required by the registered design, {arm}"
        yield _fact(SOURCE_STATISTICS, f"{where}.required_per_arm.{arm}", label, str(number))
    label = "players required by the registered design, in all"
    yield _fact(SOURCE_STATISTICS, f"{where}.required_total", label, str(power.required_total))
    label = "players achievable in the planned duration, in all"
    yield _fact(SOURCE_STATISTICS, f"{where}.achievable_total", label, str(power.achievable_total))


def _guardrails(summary: GuardrailView | None) -> Iterator[Fact]:
    if summary is None:
        return
    for name, label in _GUARDRAIL_COUNTS:
        where = f"statistics.guardrails.{name}"
        yield _fact(SOURCE_STATISTICS, where, label, str(getattr(summary, name)))


def _summary_lines(lines: tuple[str, ...]) -> Iterator[Fact]:
    for number, line in enumerate(lines):
        label = f"{line.partition(':')[0]} summary line"
        yield _words(SOURCE_RESULTS, f"summary_lines[{number}]", label, line)


def _findings(findings: tuple[FindingView, ...]) -> Iterator[Fact]:
    """One entry per finding, with the severity Referee gives it after escalation (so that a
    blocker is never listed as a warning), each followed by the evidence its rule may add."""
    seen = {"design": 0, "results": 0}
    for finding in findings:
        source = SOURCE_DESIGN if finding.review == "design" else SOURCE_RESULTS
        where = f"findings[{seen[finding.review]}]"
        seen[finding.review] += 1
        yield _words(source, where, f"{finding.rule_id} finding, {finding.severity}", finding.title)
        for path, label, text, unit in _evidence(finding.rule_id, finding.evidence):
            yield _fact(source, f"{where}.evidence.{path}", label, text, unit)


def _evidence(
    rule: str, evidence: Mapping[str, Any]
) -> Iterator[tuple[str, str, str, Unit | None]]:
    """The (path, label, text, unit) of what the evidence of a finding may add.

    Counts and shares of players only. The allocation, the chi-square and the p values of RES-001
    and the sizes of RES-002 are in the statistics already; the notes and every estimate of
    RES-004, RES-007, RES-008, RES-012 and RES-013 are not here, because they repeat the effect.
    """
    if rule == "RES-002":  # no `missing` when the design cannot be sized
        for arm, number in evidence.get("missing", {}).items():
            label = f"players missing against the registered size, {arm}"
            yield f"missing.{arm}", label, str(number), None
    elif rule == "RES-012":
        late = "first exposed after their first purchase"
        for arm, number in evidence["late"].items():
            yield f"late.{arm}", f"players {late}, {arm}", str(number), None
        yield "late_total", f"players {late}, in all", str(evidence["late_total"]), None
        for arm, share in evidence["late_share_of_exposed"].items():
            if share is not None:  # an arm nobody was exposed in
                label = f"share of exposed players {late}, {arm}"
                yield f"late_share_of_exposed.{arm}", label, f"{share:.4f}", "fraction"
        for key, label in (
            ("share_of_assigned", f"share of assigned players {late}"),
            ("share_of_purchasers", f"share of purchasers {late}"),
        ):
            yield key, label, f"{evidence[key]:.4f}", "fraction"
    elif rule == "RES-013":
        for arm, changed in evidence["arms"].items():
            for number, version in enumerate(changed["versions"]):
                label = f"players on configuration version {version['version']}, {arm}"
                yield f"arms.{arm}.versions[{number}].players", label, str(version["players"]), None


def _effect(run: RefereeRun) -> Iterator[Fact]:
    """The effect rows of a verdict that is not invalid: per arm against control, the arms' means
    or rates, then the unadjusted estimate, then the CUPED block when Referee made one."""
    effect = run.effect
    control = next(arm.name for arm in run.spec.arms if arm.is_control)
    binary = effect.kind == "binary"
    noun = "rate" if binary else "mean"
    amount: Unit | None = None if binary else "money" if _CURRENCY.search(effect.metric) else None
    level: Unit | None = "fraction" if binary else amount  # an arm's rate or mean
    gap: Unit | None = "pp" if binary else amount  # the difference of two of them and its ends
    plural = "" if effect.comparisons == 1 else "s"
    corrected = f"corrected for {effect.comparisons} comparison{plural} ({effect.adjustment})"

    def estimate(
        view: EffectRow | AdjustedView, where: str, name: str, kind: str
    ) -> Iterator[Fact]:
        # `kind` is the plain difference of means or the CUPED-adjusted one; the p value
        # `corrected` for several arms is Referee's adjusted_p_value, a different adjustment
        for field, what, unit in (
            ("difference", f"difference, {kind}, treatment minus control", gap),
            ("ci_low", f"difference, {kind}, 95% interval: low", gap),
            ("ci_high", f"difference, {kind}, 95% interval: high", gap),
            (
                "relative_difference",
                f"relative difference, {kind}, as a fraction of the control {noun}",
                "fraction",
            ),
            ("p_value", f"p value, {kind}, two-sided", None),
            ("adjusted_p_value", f"p value, {kind}, two-sided, {corrected}", None),
        ):
            value = getattr(view, field)
            if value is None:  # a relative difference has no control mean to divide by
                continue
            if field.endswith("p_value"):
                yield _p_value(SOURCE_RESULTS, f"{where}.{field}", f"{name}: {what}", value)
            else:
                text = f"{value:.6f}"
                yield _fact(SOURCE_RESULTS, f"{where}.{field}", f"{name}: {what}", text, unit)

    for number, row in enumerate(effect.rows):
        where, name = f"effect.arms[{number}]", f"{row.arm} vs {control}, {effect.metric}"
        if row.error is not None:  # Referee's words, and no number
            yield _words(SOURCE_RESULTS, f"{where}.error", f"{name}: no estimate", row.error)
            continue
        for field, arm in (("mean_treatment", row.arm), ("mean_control", control)):
            text = f"{getattr(row, field):.6f}"
            yield _fact(SOURCE_RESULTS, f"{where}.{field}", f"{name}: {noun}, {arm}", text, level)
        yield from estimate(row, where, name, "unadjusted")
        if row.adjusted is None:
            continue
        if row.adjusted.error is not None:
            label = f"{name}: no estimate, CUPED-adjusted"
            yield _words(SOURCE_RESULTS, f"{where}.adjusted.error", label, row.adjusted.error)
        else:
            yield from estimate(row.adjusted, f"{where}.adjusted", name, "CUPED-adjusted")


def computed_counts_facts(run: CountsRun) -> tuple[Fact, ...]:
    """Return the counts-level computed facts in a fixed, append-only order:
    the sample ratio check (only when run.srm is not None), then the rates with their Wilson
    intervals and the difference (only when the sample ratio check did not flag)."""
    control, treatment = run.control.name, run.treatment.name
    facts: list[Fact] = []
    if run.srm is not None:
        arms = {"control": control, "treatment": treatment}
        facts += _sample_ratio(run.srm, SOURCE_COUNTS, "srm", "units", arms)
    # arms that are not what was planned are not compared: no rate, difference or p value is cited
    if run.srm is None or not run.srm.flagged:
        for role, name, rate in (
            ("control", control, run.control_rate),
            ("treatment", treatment, run.treatment_rate),
        ):
            for field, what in (
                ("rate", "rate"),
                ("ci_low", "rate, 95% Wilson interval, low"),
                ("ci_high", "rate, 95% Wilson interval, high"),
            ):
                where, text = f"{role}_rate.{field}", f"{getattr(rate, field):.6f}"
                facts.append(_fact(SOURCE_COUNTS, where, f"{name}: {what}", text, "fraction"))
        for field, what in (
            ("difference", "difference, treatment minus control"),
            ("ci_low", "difference, 95% interval (Wald): low"),
            ("ci_high", "difference, 95% interval (Wald): high"),
        ):
            where, text = f"difference.{field}", f"{getattr(run.difference, field):.6f}"
            facts.append(_fact(SOURCE_COUNTS, where, what, text, "pp"))
        label = "difference: two-sided p value (pooled z test)"
        facts.append(_p_value(SOURCE_COUNTS, "difference.p_value", label, run.difference.p_value))
    return tuple(facts)
