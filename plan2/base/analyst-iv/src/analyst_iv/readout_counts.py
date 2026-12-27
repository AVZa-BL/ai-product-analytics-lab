"""The counts path as a function: a per-arm summary to a readout, without a verdict.

The counts mapping says which cells are the units and the successes of which arm; Referee's own
counts-level functions then run on those four numbers (the sample ratio check, the two rates with
Wilson intervals, the difference). No Referee review runs, so the gates are those of a readout
without a verdict: causal wording and ship are closed whatever the numbers say.

The order is part of the rules. When the sample ratio check flags, the arms are not the ones that
were planned, so the ledger holds no rate, difference or p value, and the sender's own printed
figures (every table cell but the four counts, every figure read from an image) are withheld from
it BEFORE the draft is asked for: the prompt shows them as WITHHELD, V1 refuses a cite of one, and
the report and the JSON print them without their text. A number that a model works out itself is
dropped by V2 and shown by code and place only. Numbers that a document states in its text
stay citable.

The function writes nothing; `readout.run_readout` calls it after the inputs were read and
the command line writes the files.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from analyst_iv import __version__
from analyst_iv.computed import computed_counts_facts
from analyst_iv.counts import run_counts_mapping, sender_figure_ids
from analyst_iv.gates import no_verdict_gates
from analyst_iv.inputs import Inputs
from analyst_iv.proposers import Proposer, ReplayProposer
from analyst_iv.referee_bridge import run_counts
from analyst_iv.repair import DEFAULT_MAX_REPAIRS, Attempt
from analyst_iv.report import Readout
from analyst_iv.verify import run_draft


def run_counts_readout(
    inputs: Inputs,
    proposer: Proposer,
    *,
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> Readout:
    """Return the Readout of a per-arm summary: status "needs_answers" when the mapping has
    questions (no Referee function ran, nothing was drafted), else "ok" or "trimmed". run is None,
    counts is set, gates are no_verdict_gates. Raises RefereeRefusal(stage="counts") when Referee
    cannot test the counts, and ProposerError when the model failed."""
    mapped = run_counts_mapping(
        inputs.ledger, proposer, max_repairs=max_repairs, on_attempt=on_attempt
    )
    check = mapped.check
    origin = proposer.origin if isinstance(proposer, ReplayProposer) else None
    logs = (*inputs.image_logs, mapped.log)
    if check.control is None or check.treatment is None:
        return Readout(
            status="needs_answers",
            inputs=inputs.records,
            ledger=inputs.ledger,
            questions=check.questions,
            registered=check.registered,
            data_map=None,
            assumptions=(*inputs.notes, *check.assumptions),
            run=None,
            gates=None,
            kept=None,
            dropped=(),
            logs=logs,
            replay_origin=origin,
            analyst_iv_version=__version__,
            referee_version=None,
        )
    counts = run_counts(check.control, check.treatment, allocation=check.allocation)
    ledger = inputs.ledger.extended(computed_counts_facts(counts))
    gates = no_verdict_gates(counts)
    registered = check.registered
    if gates.effect_withheld:
        withheld = sender_figure_ids(ledger, check)
        ledger = ledger.withhold(withheld)
        # What a success is may be quoted from a cell that was just withheld: the quote would
        # print the sender's figure, so it is emptied and the report names the cell instead.
        registered = tuple(
            replace(item, quote="")
            if item.path == "counts.metric" and withheld.intersection(item.cites)
            else item
            for item in registered
        )
    drafted = run_draft(
        ledger,
        gates,
        proposer,
        arms=(counts.control.name, counts.treatment.name),
        max_repairs=max_repairs,
        on_attempt=on_attempt,
    )
    return Readout(
        status="trimmed" if drafted.dropped else "ok",
        inputs=inputs.records,
        ledger=ledger,
        questions=(),
        registered=registered,
        data_map=None,
        assumptions=(*inputs.notes, *check.assumptions),
        run=None,
        gates=gates,
        kept=drafted.kept,
        dropped=drafted.dropped,
        logs=(*logs, drafted.log),
        replay_origin=origin,
        analyst_iv_version=__version__,
        referee_version=counts.referee_version,
        counts=counts,
    )
