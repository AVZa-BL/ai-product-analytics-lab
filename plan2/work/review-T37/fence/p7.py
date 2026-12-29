import io, contextlib
from h import *
from analyst_iv_diagnose.cli import main
HRET = """metric: D1 retention of installs
definition: share of installs that return on the day after install
current: 2026-11-23..2026-11-29
base: 2026-11-16..2026-11-22
headline: retention
basis: week_over_week
as_of: 2026-12-01
time_zone: UTC
retention.metric: D1 retention of installs
retention.kind: on
retention.return_event: any session
retention.anchor_event: install
retention.denominator: all_installs
retention.window_model: calendar
retention.lag_days: 0
retention.ages: 1
"""
if __name__ == "__main__":
    d = setup(header=HRET)
    for flags in (["--header", str(d/"header.md"), "--breakdown", str(d/"breakdown.csv"), "--retention", str(d/"retention.csv")],
                  ["--header", str(d/"header.md"), "--retention", str(d/"retention.csv"), "--changelog", str(d/"changelog.csv")],
                  ["--header", str(d/"header.md"), "--changelog", str(d/"changelog.csv")]):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = main(["diagnose", *flags, "--no-model", "--out", str(d/("o"+str(len(flags))))])
        print(code, err.getvalue()[:700])
