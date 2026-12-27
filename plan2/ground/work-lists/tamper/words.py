"""The closed word lists of Analyst's IV Diagnose (slice 2), as data.

Transcribed by hand from the committed contract, revision 8
(docs/design/2026-12-02-analyst-iv-diagnose-contract.md), not copied from any code.
Standalone, standard library only. Tuples of strings; a lemma table is a dict
lemma -> forms. "Form" means one comma-separated item of a list as the contract
prints it: a two-word item (`driven by`, `as soon as`) is one form, and a form
that contains another form (`driven by` holds `driven`) is still its own form.

Where each constant comes from (contract section, line numbers of the committed file):

  7.4 (line 353-362)  READ_SOURCE, INSTRUMENTATION_AUDIT, SHARE_PERCENT, DURATION_WEEKS,
                      WITHIN_DAYS, EVENT_KINDS (and LIST_TEXT, how 3.4 prints a list)
  9.1 (line 510-517)  CAUSE_KINDS, READ_SOURCE_BY_CAUSE_KIND (the registry that 7.4 refers to)
  6   (line 298-306)  CHECK_SHORT_NAMES (named by the Closed-world row of 8.4)
  8.4 (line 424-444)  one constant per word class, in the order of the table:
        CAUSAL (D14, lemma table)               CONFIDENCE (D14)
        QUANTIFIER (D6)                         COUNTERFACTUAL (D6)
        EQUIVALENCE (D6)                        NOISE, NOISE_UNUSUAL (D8)
        RANGE_COMPARATIVE (D8; the explicit list of the Range phrases row)
        RANGE_LOOSE (D8; JUDGMENT: the loose forms the same row names in prose)
        RANGE_REGISTERED (D8; the allowed phrases of the same row)
        TIME_AFTER, TIME_WHEN, TIME_FREE (D6)   FORECAST (D6)
        VERDICT, REFUTATION (D14), FIT (D15)    DIRECTION_UP, DIRECTION_DOWN (D6; an agreement rule, not a refusal list)
        SHARE (D9), COINCIDENCE (D13)           SINGLING_OUT (D13)
        CLOSED_WORLD (D12, lemma table), CLOSED_WORLD_CLASSES
        MIX_RATE (D10)
        RETENTION_REFUSED, RETENTION_HYPOTHESIS_ONLY, RETENTION_ALLOWED_WITH_INTERVAL (D19)
        PREMISE_AGREE, PREMISE_DISAGREE (D18)
        REGISTERED_PHRASES (the phrases removed before the class scan), EVENT_NOUNS
  Two refusal lists that are NOT in 8.4 but that the each-form test of the design counts:
  8.3 (line 419, D13 absence)  ABSENCE_FORMS
  8.6 (line 464, D16 free text) FREE_TEXT_MARKERS

Run `python words.py` for the number of forms per class.
"""

# ---------------------------------------------------------------------------
# 7.4 Registered lists
# ---------------------------------------------------------------------------

READ_SOURCE = (
    "acquisition_calendar", "marketing_calendar", "holiday_calendar", "release_notes",
    "sdk_changelog", "store_listing_history", "incident_log", "tracking_plan",
    "experiment_readout",
)
INSTRUMENTATION_AUDIT = ("sdk_changelog", "server_logs", "tracking_plan")
SHARE_PERCENT = ("5%", "10%", "20%")  # the text of the `parameters` entry: "5%, 10%, 20%"
DURATION_WEEKS = ("1", "2", "4")
WITHIN_DAYS = ("7", "14", "28")
EVENT_KINDS = (
    "release", "campaign", "incident", "holiday", "experiment_ramp",
    "definition_change", "tracking_change",
)
# 3.4: each list is written in the `parameters` entry as 7.4 prints it (the sources joined by ", ")
LIST_TEXT = {
    "read_source": ", ".join(READ_SOURCE),
    "instrumentation_audit": ", ".join(INSTRUMENTATION_AUDIT),
    "share_percent": ", ".join(SHARE_PERCENT),
    "duration_weeks": ", ".join(DURATION_WEEKS),
    "within_days": ", ".join(WITHIN_DAYS),
}

# ---------------------------------------------------------------------------
# 9.1 Cause table (the registry of sources per cause kind; 7.4 says "A source is added by
# editing the registry")
# ---------------------------------------------------------------------------

CAUSE_KINDS = (
    "release_content", "acquisition", "campaign", "holiday", "instrumentation", "other_external",
)
# the `read_source` column of 9.1 (the instrumentation row lists `read_source` tracking_plan,
# sdk_changelog; its `instrumentation_audit` sources are INSTRUMENTATION_AUDIT)
READ_SOURCE_BY_CAUSE_KIND = {
    "release_content": ("release_notes", "sdk_changelog"),
    "acquisition": ("acquisition_calendar", "marketing_calendar", "store_listing_history"),
    "campaign": ("marketing_calendar",),
    "holiday": ("holiday_calendar",),
    "instrumentation": ("tracking_plan", "sdk_changelog"),
    "other_external": ("incident_log", "experiment_readout"),
}

# ---------------------------------------------------------------------------
# 6 Data checks: the short names (the first column's brackets)
# ---------------------------------------------------------------------------

CHECK_SHORT_NAMES = {
    "window_shape": "window shape",
    "partial_window": "partial window",
    "rows_complete": "missing or duplicate rows",
    "parts_sum_to_total": "parts sum to total",
    "late_arriving_data": "late-arriving data",
    "definition_or_tracking_change": "definition or tracking change",
    "players_tie_out": "players tie-out",
}

# ---------------------------------------------------------------------------
# 8.4 Word classes
# ---------------------------------------------------------------------------

# Causal (D14), lemma table; "Refused in every section and kind, in hypotheses too."
CAUSAL = {
    "cause": ("cause", "causes", "caused", "causing"),
    "drive": ("drive", "drives", "drove", "driven", "driving", "driven by"),
    "due to": ("due to",),
    "because": ("because", "because of"),
    "owe": ("owing to",),
    "thanks": ("thanks to",),
    "lead to": ("lead to", "leads to", "led to", "leading to"),
    "result in": ("result in", "results in", "resulted in", "resulting in"),
    "responsible": ("responsible for",),
    "attribute": ("attribute to", "attributes to", "attributed to", "attributing to", "attributable to"),
    "contribute": ("contribute to", "contributes to", "contributed to", "contributing to"),
    "as a result": ("as a result",),
    "response": ("in response to",),
    "stem": ("stem from", "stems from", "stemmed from", "stemming from"),
    "trigger": ("trigger", "triggers", "triggered", "triggering"),
    "blame": ("blame", "blames", "blamed", "blaming", "culprit"),
    "behind": ("is behind", "are behind", "was behind", "were behind", "being behind"),
    "explain": ("explain", "explains", "explained", "explaining", "explained by"),
    "reason": ("the reason", "is why"),
    "lift": ("lift", "lifts", "lifted", "lifting"),
    "boost": ("boost", "boosts", "boosted", "boosting"),
    "effect": ("effect of", "impact of"),
    "give rise": ("give rise to", "gives rise to", "gave rise to", "giving rise to"),
    "come from": ("come from", "comes from", "came from", "coming from"),
    "hurt": ("hurt", "hurts", "hurting"),
    "reduce": ("reduce", "reduces", "reduced", "reducing"),
    "associate": ("associated with", "linked to", "tied to"),
    "suggest": ("suggest", "suggests", "suggested", "suggesting"),
    "involve": ("involved in",),
    "point to": ("point to", "points to", "pointed to", "pointing to"),
}

# Confidence (D14)
CONFIDENCE = (
    "likely", "unlikely", "probably", "probable", "plausible", "plausibly", "clearly",
    "certainly", "surely", "obviously", "undoubtedly", "evidently", "apparently",
    "presumably", "definitely",
)

# Quantifier, size, evaluation (D6); `both` stands only in the reversal form of D10
QUANTIFIER = (
    "most", "mostly", "largely", "almost", "nearly", "all of", "half", "a few", "each",
    "every", "sharp", "sharply", "slight", "slightly", "large", "small", "big", "flat",
    "majority", "minority", "nobody", "no one", "none of", "good", "bad", "poor",
    "healthy", "strong", "weak", "benchmark", "typical", "minor", "major", "dominant",
    "dominated", "dominates", "largest", "biggest", "both",
)

# Counterfactual (D6); except the registered form (REGISTERED_PHRASES)
COUNTERFACTUAL = ("expected", "normally", "would", "without", "otherwise", "absent")

# Equivalence (D6); `complete` is allowed only in `rerun when <ISO date> is complete`
EQUIVALENCE = (
    "unchanged", "stable", "steady", "no change", "no effect", "no difference", "clean",
    "fine", "unaffected", "no bots", "no tracking change", "the same as", "complete",
    "stayed the same", "held at", "sound", "intact", "normal", "did not change",
    "did not move", "barely", "held up", "not affected", "nothing happened", "no sign of",
)

# Noise and size of result (D8): two lists in the row (the second after the `;`);
# `unusual` only with `larger than all N earlier changes` and p_min <= p_min_act
NOISE = (
    "real", "significant", "significantly", "anomaly", "anomalous", "abnormal", "abnormally",
    "spike", "spiked", "plunge", "plunged", "noise", "noisy", "trend", "trending", "outlier",
    "surge", "surged", "unprecedented",
)
NOISE_UNUSUAL = ("unusual", "unusually")

# Range phrases (D8). The row's Words cell holds the four registered phrases (allowed only
# with the range entry of the declared series and window); the Rule cell holds two refusal lists.
RANGE_REGISTERED = (
    "larger than all N earlier changes",  # the declared segment's value may stand before `changes`
    "within the range of the N earlier changes",
    "cannot be judged: history too short",
    "K of M looks exceeded",
)
# the other registered pieces the row names inside those sentences
RANGE_REGISTERED_PARTS = (
    "measured from the median of the N and this change, M",
    "the smallest p this check can give",
)
# 1. the explicit list: "In any sentence that cites a `range` entry, comparatives and
#    superlatives are refused outside the registered phrases"
RANGE_COMPARATIVE = (
    "than", "more", "less", "least", "larger", "greater", "bigger", "deeper", "steeper",
    "further", "farther", "higher", "lower", "greatest", "deepest", "steepest", "smallest",
    "lowest", "highest", "best", "worst", "beyond", "outside", "inside", "exceed", "exceeds",
    "exceeded", "exceeding", "record", "ever", "never", "any earlier", "every earlier",
    "all earlier", "no earlier",
)
# 2. JUDGMENT: "Every loose form is detected (`greater`, `bigger`, `further`, `more extreme
#    than all or any earlier changes`; `usual`, `normal` or `typical range`, `variation`,
#    `band`; `outside`, `inside` or `within the range`; `largest`, `biggest`, `smallest ...
#    in the history`)". Prose, not a comma list: expanded here by one reading of the prose
#    (`a, b or c range` read as `a range`, `b range`, `c range`; `...` stands for up to three words).
RANGE_LOOSE = (
    "greater", "bigger", "further",
    "more extreme than all earlier changes", "more extreme than any earlier changes",
    "usual range", "normal range", "typical range", "variation", "band",
    "outside the range", "inside the range", "within the range",
    "largest", "biggest", "smallest ... in the history",
)

# Time words (D6): the first five are refused in kinds coincides, hypothesis and acts and
# elsewhere allowed only with an ISO date in the sentence; the second five are refused in
# every kind (`rerun when <date> is complete` and the frame F6 are registered). `before` is free.
TIME_AFTER = ("after", "following", "since", "afterwards", "subsequently")
TIME_WHEN = ("when", "once", "whenever", "as soon as", "at the time")
TIME_FREE = ("before",)

# Forecast and persistence (D6)
FORECAST = (
    "will", "going forward", "continues", "continue to", "is falling", "is rising",
    "keeps falling", "next week", "extrapolate",
)

# Verdict, proof, refutation, fit (D14, D15): three lists in the row
VERDICT = (
    "verdict", "Referee", "cleared", "approved", "confirm", "confirms", "confirmed", "prove",
    "proves", "proved", "proven", "demonstrate", "demonstrates", "demonstrated",
)
REFUTATION = (
    "contradict", "contradicts", "contradicted", "refute", "refutes", "refuted", "disprove",
    "disproves", "disproved", "rule out", "rules out", "ruled out", "argue against",
    "argues against", "weigh against", "weighs against", "at odds with", "do not support",
    "does not support", "undermine", "undermines", "undermined",
)
# fit words: refused in a model sentence; `is consistent with` is allowed in kind `coincides`,
# `matches` and `agrees` in premise agreement (D18)
FIT = ("fit", "fits", "does not fit", "is consistent with", "matches", "agrees with")

# Direction (D6): an agreement rule (a direction word must agree with the sign of the figure
# next to it), not a refusal list
DIRECTION_UP = (
    "rose", "rise", "rises", "risen", "grew", "gained", "increased", "higher", "up", "above",
)
DIRECTION_DOWN = (
    "fell", "fall", "falls", "fallen", "dropped", "decreased", "declined", "lost", "lower",
    "down", "below",
)

# Share and coincidence (D9, D13): "Only in kind `accounts` (with a split cited) or in the
# frames of D13." Two lists in the row.
SHARE = (
    "accounts for", "account for", "is concentrated in", "are concentrated in", "offset",
    "offsets", "offsetting",
)
COINCIDENCE = ("coincides with", "coincide with", "is consistent with", "is one of", "precedes")

# Singling out (D13): refused in every sentence that declares an event or cites an `event` entry
SINGLING_OUT = ("only", "sole", "single", "alone", "no other", "uniquely", "unique", "lone")

# Closed world (D12): a lemma table, every form written out. The six groups of the row are
# the cause kinds of 9.1 (the row writes `release content` and `other external`).
CLOSED_WORLD_CLASSES = {
    "release_content": (
        "release", "update", "patch", "rollout", "launch", "version", "redesign", "onboarding",
        "tutorial", "feature", "ship", "deploy", "push", "build", "go live",
    ),
    "acquisition": ("acquisition", "advertising", "store featuring"),
    "campaign": ("campaign", "promotion", "sale", "offer", "discount", "live event"),
    "holiday": ("holiday", "season", "payday"),
    "instrumentation": (
        "SDK", "tracking change", "logging", "bug", "bots", "telemetry", "definition change",
    ),
    "other_external": ("outage", "news", "competitor"),
}
CLOSED_WORLD = {
    # release content
    "release": ("release", "releases", "released", "releasing"),
    "update": ("update", "updates", "updated", "updating"),
    "patch": ("patch", "patches", "patched", "patching"),
    "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
    "launch": ("launch", "launches", "launched", "launching"),
    "version": ("version", "versions"),
    "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
    "onboarding": ("onboarding",),
    "tutorial": ("tutorial", "tutorials"),
    "feature": ("feature", "features"),
    "ship": ("ship", "ships", "shipped", "shipping"),
    "deploy": ("deploy", "deploys", "deployed", "deploying"),
    "push": ("push", "pushes", "pushed", "pushing"),
    "build": ("build", "builds"),
    "go live": ("go live", "goes live", "went live", "going live"),
    # acquisition
    "acquisition": ("acquisition",),
    "advertising": ("advertising", "advertisement", "advertisements"),
    "store featuring": ("store featuring",),
    # campaign
    "campaign": ("campaign", "campaigns"),
    "promotion": ("promotion", "promotions"),
    "sale": ("sale", "sales"),
    "offer": ("offer", "offers", "offered", "offering"),
    "discount": ("discount", "discounts", "discounted"),
    "live event": ("live event", "live events"),
    # holiday
    "holiday": ("holiday", "holidays"),
    "season": ("season", "seasons", "seasonal"),
    "payday": ("payday", "paydays"),
    # instrumentation
    "SDK": ("SDK", "SDKs"),
    "tracking change": ("tracking change", "tracking changes"),
    "logging": ("logging",),
    "bug": ("bug", "bugs"),
    "bots": ("bot", "bots"),
    "telemetry": ("telemetry",),
    "definition change": ("definition change", "definition changes"),
    # other external
    "outage": ("outage", "outages"),
    "news": ("news",),
    "competitor": ("competitor", "competitors"),
}

# Mix and rate (D10): refused in a sentence about a rate or a mix effect
MIX_RATE = (
    "no mix effect", "no rate effect", "pure rate change", "pure mix", "pure", "purely",
    "entirely", "solely", "merely", "only in the mix", "not in what players do",
)

# Retention and lifecycle (D19): three lists in the row
RETENTION_REFUSED = (
    "hazard", "survival", "churn faster", "lifetime", "left the game", "players left", "quit",
    "lost for good", "gone for good", "abandoned", "individual players", "individual users",
    "final", "settled", "locked",
)
RETENTION_HYPOTHESIS_ONLY = ("cohort quality", "the release hit everyone")  # refused in kind hypothesis only
# allowed with the interval entries cited (`distinguishable ...` needs `binomial noise only` in
# the sentence and the `looks` entries cited): allowed forms, not a refusal list
RETENTION_ALLOWED_WITH_INTERVAL = (
    "distinguishable from sampling noise", "not distinguishable from sampling noise",
    "binomial noise only",
)

# Premise agreement (D18)
PREMISE_AGREE = ("is right", "is correct", "agrees", "matches")
PREMISE_DISAGREE = ("is wrong", "is incorrect", "differs", "overstates", "understates", "is off")

# Registered phrases (8.4, first paragraph): removed before the class scan. `<...>` are slots.
REGISTERED_PHRASES = (
    "mix effect", "rate effect", "volume effect", "numerator effect", "denominator effect",
    # the range phrases of D8
    "larger than all N earlier changes", "within the range of the N earlier changes",
    "cannot be judged: history too short", "K of M looks exceeded",
    # the counterfactual form
    "holding <factor> at its two-period average, <metric> would have <risen / fallen / changed> by <figure>",
    "rerun when <date> is complete",
    # the reversal form (D10)
    "although the rate rose in both <noun>",
    # of D13
    "a cause that is not logged cannot be found",
    # and the frame F6 (D13): `is dated <date>, <N> days after the onset of <series>`
    "is dated <date>, <N> days after the onset of <series>",
)
# Event nouns: allowed when the event's entry is cited, with the words of the event's own text
EVENT_NOUNS = (
    "release", "campaign", "incident", "holiday", "experiment", "ramp", "definition change",
    "tracking change",
)

# ---------------------------------------------------------------------------
# Refusal lists outside 8.4 that the design's each-form test counts (design line 200: "the
# each-form test with its 487 forms")
# ---------------------------------------------------------------------------

# 8.3, D13 absence: "refused unless the sentence cites `candidates.n_on_onset_day` and it reads 0"
ABSENCE_FORMS = (
    "no listed event", "no listed events", "no event", "no events", "none of the listed",
    "nothing in the log", "the log has no", "no logged",
)
# 8.6, D16 free text: the relative and purpose markers refused in the first clause
FREE_TEXT_MARKERS = (
    "that", "which", "whose", "who", "whom", "so that", "in order to", "make", "makes", "made",
    "making", "the problem", "the issue", "the culprit", "behind", "to undo", "to stop",
    "to restore", "to reverse", "to fix", "to prevent", "to recover", "to raise", "to improve",
    "to end", "to halt", "to avoid", "to protect", "to reclaim", "to bring back", "to get back",
    "to win back",
)


def _flat(table):
    return tuple(form for forms in table.values() for form in forms)


# every constant that is a word class, with the number of forms it holds
CLASSES = {
    "causal": _flat(CAUSAL),
    "confidence": CONFIDENCE,
    "quantifier": QUANTIFIER,
    "counterfactual": COUNTERFACTUAL,
    "equivalence": EQUIVALENCE,
    "noise": NOISE,
    "noise_unusual": NOISE_UNUSUAL,
    "range_comparative": RANGE_COMPARATIVE,
    "range_loose": RANGE_LOOSE,
    "time_after": TIME_AFTER,
    "time_when": TIME_WHEN,
    "forecast": FORECAST,
    "verdict": VERDICT,
    "refutation": REFUTATION,
    "fit": FIT,
    "direction_up": DIRECTION_UP,
    "direction_down": DIRECTION_DOWN,
    "share": SHARE,
    "coincidence": COINCIDENCE,
    "singling_out": SINGLING_OUT,
    "closed_world": _flat(CLOSED_WORLD),
    "mix_rate": MIX_RATE,
    "retention_refused": RETENTION_REFUSED,
    "retention_hypothesis_only": RETENTION_HYPOTHESIS_ONLY,
    "retention_allowed_with_interval": RETENTION_ALLOWED_WITH_INTERVAL,
    "premise_agree": PREMISE_AGREE,
    "premise_disagree": PREMISE_DISAGREE,
    "absence": ABSENCE_FORMS,
    "free_text_marker": FREE_TEXT_MARKERS,
}


if __name__ == "__main__":
    total = 0
    for name, forms in CLASSES.items():
        print(f"{name:34s}{len(forms):4d}")
        total += len(forms)
    print(f"{'all classes above':34s}{total:4d}")
    print()
    print("7.4: read_source", len(READ_SOURCE), "instrumentation_audit", len(INSTRUMENTATION_AUDIT),
          "share_percent", len(SHARE_PERCENT), "duration_weeks", len(DURATION_WEEKS),
          "within_days", len(WITHIN_DAYS), "event kinds", len(EVENT_KINDS))
    print("causal lemmas", len(CAUSAL), "closed-world lemmas", len(CLOSED_WORLD),
          "closed-world classes", len(CLOSED_WORLD_CLASSES))
