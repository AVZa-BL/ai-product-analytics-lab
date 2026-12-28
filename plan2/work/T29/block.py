def _cited(sentence: Sentence, ledger: Ledger) -> list[tuple[Location, str]]:
    """The location and the text of each entry that the sentence cites."""
    found = []
    for cite in sentence.distinct_cites:
        entry = ledger.get(cite)
        if entry is not None and family_of(entry.location) is not None:
            found.append((parse(entry.location), entry.text))
    return found


def _stands(cited: list[tuple[Location, str]], kind: str, stat: str, **keys: str) -> str | None:
    """The text of the cited entry of this kind, statistic and keys, or None when none is cited."""
    for location, text in cited:
        if location.kind == kind and location.keys["stat"] == stat:
            if all(location.keys.get(key) == value for key, value in keys.items()):
                return text
    return None


def _relation(
    sentence: Sentence, cited: list[tuple[Location, str]], related: set[str]
) -> list[_Line]:
    """D13: a hypothesis or an action that declares an event cites an entry of the event's
    relation, when the ledger holds one."""
    event = sentence.event
    if event is None or event not in related or sentence.kind not in ("hypothesis", "acts"):
        return []
    if any(location.kind == "relation" and location.keys["ev"] == event for location, _ in cited):
        return []
    return [("D13", f"the event's relation is not cited: cite an entry of the relation of {event}")]


def _shape(sentence: Sentence, gate: EventGate) -> list[_Line]:
    """D16: a typed `run_check` is written `Run a <check> of <event name> for <share>% of <scope>
    for <weeks> weeks` (a check that holds a share out) or `Run a <check> of <event name> and read
    the move within <days> days`, then `;` and its statements, and its `expect` repeats the
    figures it writes."""
    check, name, expect = sentence.check or "", re.escape(gate.name), sentence.expect
    head = rf"Run a {check} of {name}"
    if check in _SHARED_TESTS:
        found = re.match(rf"{head} for (\d+)% of .+? for (\d+) weeks(;|$)", sentence.text)
        written = found and (found[1], found[2])
        expected = expect and (expect.share_percent, expect.duration_weeks)
    else:
        found = re.match(rf"{head} and read the move within (\d+) days(;|$)", sentence.text)
        written = found and (found[1],)
        expected = expect and (expect.within_days,)
    if not found:
        said = f"shape: write `Run a {check} of {gate.name} for <share>% of <scope> for <weeks> "
        return [("D16", said + "weeks` or `Run a <check> of <event name> and read the move within <days> days`")]
    if expected is not None and written != expected:
        return [("D16", f"expect figure: the sentence writes {written}, expect says {expected}")]
    return []


def _holds(
    sentence: Sentence, gate: EventGate, cited: list[tuple[Location, str]]
) -> list[_Line]:
    """Conditions 5 and 6, which the sentence holds: the cites that print the overlap counts, L and
    the caveat, the counts and `the log may be incomplete` in its words, the installs statement
    when a rival fits, and every phrase of `gate.unread` named."""
    overlaps = _stands(cited, "relation", "overlaps", ev=gate.ev)
    in_scope = _stands(cited, "relation", "overlaps_in_scope", ev=gate.ev)
    days = _stands(cited, "parameters", "value", name="L")
    lines: list[_Line] = []
    if None in (overlaps, in_scope, days) or _stands(cited, "coverage", "caveat") is None:
        said = "condition 5: cite relation.overlaps and relation.overlaps_in_scope of the event, "
        lines.append(("D16", said + "parameters.L and coverage.caveat"))
    else:
        counts = f"other listed events within {days} days of the onset: {overlaps}, {in_scope}"
        if f"{counts} of them in its scope" not in sentence.text:
            lines.append(("D16", f"condition 5: state `{counts} of them in its scope`"))
    if "the log may be incomplete" not in sentence.text:
        lines.append(("D16", "condition 5: say that the log may be incomplete"))
    segment = gate.scope.partition("=")[2]
    if any(rival.fit.state == "fits" for rival in gate.rivals):
        if f"{segment} installs" not in sentence.text:
            lines.append(("D16", f"installs statement: a rival fits, so write `{segment} installs`"))
    text = sentence.text.lower()
    lines += [
        ("D16", f"condition 6: name `{phrase}` as not checked, in the words of gate.unread")
        for phrase in gate.unread
        if phrase.lower() not in text
    ]
    return lines


def _order(gate: EventGate, report: DraftReport) -> list[_Line]:
    """Condition 7: for every rival whose distinguishing prediction is not `does_not_fit`, an
    `investigate` sentence of the rival's cause kind, for the event's segment, that reads a source
    registered for that kind (a `split_by` cannot, nor another segment's investigation)."""
    lines: list[_Line] = []
    for rival in gate.rivals:
        if rival.fit.state == "does_not_fit":
            continue
        discharged = any(
            other.action == "investigate"
            and other.cause_kind == rival.cause_kind
            and other.segment == gate.scope
            and (other.check or "").partition(" ")[0] == "read_source"
            and (other.check or "").partition(" ")[2] in rival.sources
            for other in report.sentences
        )
        if not discharged:
            said = f"condition 7: an investigate sentence of cause kind {rival.cause_kind} for "
            lines.append(("D16", said + f"{gate.scope} that reads {' or '.join(rival.sources)}"))
    return lines


def _free_text(sentence: Sentence, gate: EventGate) -> list[_Line]:
    """D16, free text: no typed test; the first clause names the event once and holds no marker of
    what the action is for; every other clause is a frame or a statement."""
    lines: list[_Line] = []
    if sentence.check or sentence.predicts or sentence.expect:
        lines.append(("D16", "free text: check, predicts and expect are none"))
    first, *rest = (clause.strip() for clause in sentence.text.split(";"))
    if first.count(gate.name) != 1:
        lines.append(("D16", f"free text: the first clause names the event once, as {gate.name}"))
    lines += [
        ("D16", f"free text: relative or purpose marker `{marker}` in the first clause")
        for marker, pattern in _MARKERS
        if pattern.search(first)
    ]
    segment = gate.scope.partition("=")[2]
    frames = (f"{gate.name} precedes the onset of ", "other listed events within ")
    for clause in rest:
        framed = clause.startswith((*frames, f"{segment} installs "))
        if not (framed or clause == "the log may be incomplete" or "could not be checked" in clause):
            lines.append(("D16", f"free text: a clause that is no frame or statement: {clause!r}"))
    return lines


def _product(
    sentence: Sentence, report: DraftReport, ledger: Ledger, gates: Gates, log: dict[str, _Logged]
) -> list[_Line]:
    """D16: a typed `run_check` or a free-text `product_action` for an event whose gate is open;
    for one that is closed, the state of its gate is the fault."""
    if sentence.event is None:
        return [("D16", "a product action declares an event of the log")]
    gate = next((held for held in gates.events if held.ev == sentence.event), None)
    if gate is None:
        return []
    if not gate.open:
        return [("D16", gate.state.removeprefix("closed at ").removeprefix("closed: "))]
    cited = _cited(sentence, ledger)
    lines: list[_Line] = []
    kind = cause_kind_of(log[gate.ev]) if gate.ev in log else None
    if sentence.cause_kind != kind:
        said = f"cause kind of {gate.ev} is {kind}, not {sentence.cause_kind}"
        lines.append(("D16", said))
    if not all(_stands(cited, "gate", stat, ev=gate.ev) for stat in ("state", "unread")):
        said = "the event's gate entry is not cited: cite gate.state and gate.unread"
        lines.append(("D16", said))
    if sentence.action == "run_check":
        typed = sentence.check in PRODUCT_CHECKS and sentence.expect
        if sentence.kind == "hypothesis" and typed:
            lines += _shape(sentence, gate)
        else:
            lines.append(("D16", "a run_check is a hypothesis with a product check and an expect"))
    elif sentence.kind != "acts":
        lines.append(("D16", "free-text action is kind acts"))
    else:
        lines += _free_text(sentence, gate)
    return [*lines, *_holds(sentence, gate, cited), *_order(gate, report)]
