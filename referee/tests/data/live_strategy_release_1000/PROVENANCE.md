# live_strategy_release_1000

The export of the lab's synthetic live-strategy scenario that Referee's `review-release` reads: the
daily KPIs of 2026-01-01 to 2026-06-29, the release calendar, the KPI catalogue and the manifest,
about 0.5 MB. The scenario ships `config_002` (upgrade costs x1.28, event rewards x0.80) and the
`season_update` live event at 2026-04-01T00:00:00Z, for every player and with no holdout; its
paid-social share of new installs goes from 25% to 45% at that instant and a progression penalty
applies to players installed after it. A snapshot used to test Referee against real lab output, in CI
and without the lab installed.

## How it was made

From the repository root, with the analytics lab's environment (DuckDB 1.5.6, pandas 2.3.3):

```bash
cd analytics-lab
bash scripts/validation/run_live_strategy_checks.sh        # generate (seed 42, 180 days, scale 1000) and build the mart
python -m analytics_lab.export_release --db game_analytics/dev.duckdb \
  --scenario live_strategy --segments platform,acquisition_channel \
  --as-of 2026-06-30T00:00:00Z --out ../referee/tests/data/live_strategy_release_1000
```

`kpi_daily.csv` is 10,800 rows: 180 dates x 6 segment combinations (platform x acquisition channel)
x 10 KPIs, long format, complete (a segment with nothing to report holds zeros, and a rate's
denominator is zero where nobody was eligible). Country is summed away. `progression_velocity` and
the median session duration are not additive and are not exported. `manifest.json` holds each
file's row count and SHA-256; `exported_at_utc` is the `--as-of` instant, and the rows stop at the
last complete day before it. The mart's rows for cohorts that are immature at an earlier look
(a D7 retention of a player installed 3 days before) hold the final values of the whole build; a
reader that is given an earlier as-of date must leave them out by the catalogue's `maturity_days`.

The exporter sets DuckDB's session time zone to UTC: the dbt views cast timestamps with time zone
to dates and timestamps in the session's zone, so without it a machine in another zone shifts every
date and instant. With it the four files are identical with the machine's zone set to UTC,
Asia/Kolkata and America/Los_Angeles (checked on the fixture; the lab test checks it on a small mart
built from the same kind of views). The CSV is written by Python. A lab test
(`tests/analysis/test_export_release.py`) regenerates the four files from the build and compares
them byte for byte; it runs in the live-strategy job of CI, after dbt has built the mart, and is
skipped where there is no build.

## What it shows, and what it does not

Measured on these files (the pre window of 56 days and post window of 28 days of the example spec):
the whole product has about 5 installs and 7 active players a day, so every daily rate rests on a
handful of players; D7 retention over the days is 21.2% before and 14.8% after the update (the
published memo's 22.00% and 18.03% are over install cohorts, not days); the paid-social share of
installs is 25.7% before and 45.2% after. `payer_conversion` and `event_participation_rate` are
zero on every day (the metrics document records that the lab emits no participation events, and
the payer count joins purchases to same-day activity and finds none), and `session_frequency` is
exactly 1 on every day. No real product's numbers are here.

## What it is not

A snapshot, not a mirror. If the lab's generator or its mart changes, this directory does not
change with it; the lab test above fails, and the files are regenerated with the commands above.
