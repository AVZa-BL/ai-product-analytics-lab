"""The pipeline as a function: read the inputs, map them, stage the data, run Referee,
draft, verify and assemble the readout.

The inputs decide the path, in code and before the model is asked about any cell: a per-arm summary
(no per-player dataset, at least one table cell) goes to `readout_counts`, which has no
verdict; everything else takes the path below. A gap in the mapping ends that path with questions
and nothing after it runs: no Referee review and no draft. Otherwise the mapped columns are staged
as the three files of Referee's data contract in a temporary folder that is removed as soon as
Referee has read it (the readout prints the data map and the assumptions instead), both reviews
run, Referee's entries join the ledger, the gates are computed once from what Referee found, and the
draft is verified against the ledger and the gates.

Nothing is written here; the command line writes the files. The report is rendered once
more to check V8 on the text that a reader will get, after the drops: Referee's blockers are
printed by code, so a report that leaves one out is a bug in the renderer and is never handed on.
"""

from __future__ import annotations

import tempfile
from collections.abc import Callable, Sequence
from pathlib import Path

from analyst_iv import __version__
from analyst_iv.computed import computed_facts
from analyst_iv.counts import uses_counts_path
from analyst_iv.draft import DraftReport
from analyst_iv.gates import Gates, compute_gates
from analyst_iv.inputs import read_inputs
from analyst_iv.ledger import Ledger
from analyst_iv.mapping import run_mapping
from analyst_iv.proposers import Proposer, ReplayProposer
from analyst_iv.readout_counts import run_counts_readout
from analyst_iv.referee_bridge import run_referee, spec_violations
from analyst_iv.repair import DEFAULT_MAX_REPAIRS, Attempt, AttemptLog
from analyst_iv.report import Readout, _attempt_line, missing_blockers, render_markdown
from analyst_iv.staging import stage
from analyst_iv.verify import run_draft
from analyst_iv.verify_claims import ship_wording, wording_faults


def run_readout(
    paths: Sequence[str | Path],
    proposer: Proposer,
    *,
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_progress: Callable[[str], None] | None = None,
) -> Readout:
    """Run the whole pipeline and return the Readout (nothing is written here).

    A per-arm summary (no per-player dataset, at least one table cell) takes the counts path
    (readout_counts): no Referee review, a readout without a verdict. Raises InputError (an input
    cannot be read), RefereeRefusal (Referee refuses the spec, the data or the counts),
    ProposerError (the model failed or gave an unusable answer) and RuntimeError (a bug: the report
    leaves out a Referee blocker). A mapping that needs answers is a Readout with status
    "needs_answers", not an exception. `on_progress` gets one line for each model attempt as it
    finishes, in the words of the report's Provenance section.
    """

    def on_attempt(attempt: Attempt) -> None:
        if on_progress is not None:
            on_progress(_progress(attempt))

    inputs = read_inputs(paths, proposer, max_repairs=max_repairs, on_attempt=on_attempt)
    if uses_counts_path(inputs):
        return run_counts_readout(inputs, proposer, max_repairs=max_repairs, on_attempt=on_attempt)
    mapped = run_mapping(
        inputs.ledger,
        inputs.tables,
        proposer,
        validate_spec=spec_violations,
        check_wording=wording_faults,
        max_repairs=max_repairs,
        on_attempt=on_attempt,
    )
    check = mapped.check
    origin = proposer.origin if isinstance(proposer, ReplayProposer) else None
    logs = (*inputs.image_logs, mapped.log)
    if check.spec is None or check.data_map is None:
        return Readout(
            status="needs_answers",
            inputs=inputs.records,
            ledger=inputs.ledger,
            questions=check.questions,
            registered=check.registered,
            data_map=check.data_map,
            assumptions=inputs.notes,
            run=None,
            gates=None,
            kept=None,
            dropped=(),
            logs=logs,
            replay_origin=origin,
            analyst_iv_version=__version__,
            referee_version=None,
        )
    with tempfile.TemporaryDirectory() as folder:
        staged = stage(check.data_map, inputs.tables, folder)
        run = run_referee(
            check.spec,
            staged.directory,
            experiment_id=staged.experiment_id,
            exported_at=check.exported_at,
        )
    ledger = inputs.ledger.extended(computed_facts(run))
    gates = compute_gates(run, randomisation_stated=check.randomisation_stated)
    ledger = ledger.withhold(_not_to_be_read(ledger, gates))
    drafted = run_draft(ledger, gates, proposer, max_repairs=max_repairs, on_attempt=on_attempt)
    readout = Readout(
        status="trimmed" if drafted.dropped else "ok",
        inputs=inputs.records,
        ledger=ledger,
        questions=(),
        registered=check.registered,
        data_map=check.data_map,
        assumptions=(*inputs.notes, *staged.assumptions),
        run=run,
        gates=gates,
        kept=drafted.kept,
        dropped=drafted.dropped,
        logs=(*logs, drafted.log),
        replay_origin=origin,
        analyst_iv_version=__version__,
        referee_version=run.referee_version,
        ship_said=sentences_that_say_ship(drafted.kept),
    )
    if left_out := missing_blockers(render_markdown(readout), run):
        raise RuntimeError(f"the report leaves out {', '.join(left_out)}, which is a bug")
    return readout


def sentences_that_say_ship(kept: DraftReport) -> frozenset[str]:
    """The ids of the kept sentences that use ship wording as V7 reads it, whatever their action
    says: while ship is open V7 refuses none of them, and the report prints what a ship rests on
    beside any sentence that says one."""
    return frozenset(sentence.id for sentence in kept.sentences if ship_wording(sentence))


def _not_to_be_read(ledger: Ledger, gates: Gates) -> frozenset[str]:
    """The ids of the adjusted estimate of every comparison that Referee says not to read (the
    covariate differs between the arms): no sentence cites it and the request shows no figure of
    it, as with the effect under an invalid verdict, but the entries keep their ids. They are the
    entries that code computed at the places `effect.arms[n].adjusted.*`; `gates.significance`
    has one item for each row of the effect table, in the order of its rows."""
    places = tuple(
        f"effect.arms[{number}].adjusted."
        for number, item in enumerate(gates.significance)
        if item.not_to_be_read
    )
    return frozenset(
        entry.id
        for entry in ledger
        if entry.trust == "computed" and entry.location.startswith(places)
    )


def _progress(attempt: Attempt) -> str:
    """The progress line of one attempt: the line that the report's Provenance prints for it."""
    log = AttemptLog(task=attempt.task, subject=attempt.subject, attempts=(attempt,))
    return _attempt_line(log, attempt)
