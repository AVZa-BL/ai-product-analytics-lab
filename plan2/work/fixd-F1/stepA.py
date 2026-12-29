import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/fixd-F1/tools")
from cut import cut
S = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/"
src = S + "src/analyst_iv_diagnose/periods.py"
cut(src, '''

def weekday_counts(window: DateRange) -> tuple[int, ...]:
    """Days per weekday, Monday first: one of each for a 7-day window."""
    counts = [0] * _WEEK_DAYS
    for day in window.dates():
        counts[day.weekday()] += 1
    return tuple(counts)


def earlier_windows(windows: Windows, n: int) -> tuple[DateRange, ...]:
    """The n windows before `windows.before`, newest first, each shifted back 7 days."""
    return tuple(windows.before.shifted(-_WEEK_DAYS * step) for step in range(1, n + 1))
''', "")
cut(src, '"""ISO date and week grammar, the windows of a run, weekday composition. A leaf below `header`."""',
    '"""ISO date and week grammar and the windows of a run. A leaf below `header`."""')
t = S + "tests/test_periods.py"
cut(t, "    earlier_windows,\n")
cut(t, "    weekday_counts,\n")
cut(t, '''

@pytest.mark.parametrize(
    ("window", "counts"),
    [
        (CURRENT, (1, 1, 1, 1, 1, 1, 1)),
        (span("2026-11-25"), (0, 0, 1, 0, 0, 0, 0)),
        (span("2026-11-23", "2026-12-02"), (2, 2, 2, 1, 1, 1, 1)),
    ],
)
def test_weekday_counts_start_on_monday(window, counts):
    assert weekday_counts(window) == counts


@pytest.mark.parametrize(
    ("windows", "n", "earlier"),
    [
        (
            Windows(current=CURRENT, base=BASE, before=BEFORE, basis="week_over_week"),
            3,
            [
                ("2026-11-02", "2026-11-08"),
                ("2026-10-26", "2026-11-01"),
                ("2026-10-19", "2026-10-25"),
            ],
        ),
        (
            Windows(
                current=span("2026-11-29"),
                base=span("2026-11-22"),
                before=span("2026-11-15"),
                basis="day_vs_week_earlier",
            ),
            2,
            [("2026-11-08", "2026-11-08"), ("2026-11-01", "2026-11-01")],
        ),
    ],
)
def test_earlier_windows_step_back_a_week_each_newest_first(windows, n, earlier):
    assert earlier_windows(windows, n) == tuple(span(*pair) for pair in earlier)
''', "")
