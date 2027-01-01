# Decision memo: `Season 11 update (upgrade costs +28%, event rewards -20%)`

A Referee release review of `config_002` against spec `season_11_update_2026_04`. Referee is advisory: it reports what moved, and does not approve or stop a release.

## Decision

Verdict: **watch**: something needs a look: a guardrail may have moved beyond its tolerance, or a KPI has stayed outside its band, or the expected KPI moved the other way.

REL-005 (warning): A KPI's baseline cannot be read as a relative change. What to do: Read such a KPI by another means, or give the export's time with `--as-of`.

REL-010 (warning): Something else was released in the window. What to do: Read the other rows before reading a level change, and where one cannot be separated say so in the decision. Do not read the change as this release's.

REL-011 (warning): A guardrail moved beyond its registered tolerance. What to do: Have the owner decide in writing whether the change is accepted. Check what else changed (REL-010), the mix of players (REL-013) and the trend (REL-018) first. Do not move the tolerance now. Where a holdout is possible, run one.

REL-013 (warning): The mix of players changed with the release. What to do: Read the within-segment change as the one the mix does not explain, and say that the segments are the ones the spec named: others may hide more.

This is a before/after comparison without a control group: it cannot separate the release from time, seasonality, the mix of players, other releases or changes in how a KPI is measured, so it says what moved and not what caused it. Keeping, shipping or rolling back the release is not decided here.

## Observed facts

| KPI | Before (mean per day) | After (mean per day) | Change | 95% interval | State |
| --- | --- | --- | --- | --- | --- |
| new_installs | 5.14286 | 5.53571 | +7.64% | -25.69% to +29.48% | as_expected |
| dau | 6.98214 | 7.21429 | +3.32% | -19.39% to +20.58% | as_expected |
| d1_retention | n/a | n/a | n/a | n/a | not_readable |
| d7_retention | 0.183754 | 0.134637 | -26.73% | -81.94% to +0.37% | watch |
| session_frequency | 1 | 1 | +0.00% | +0.00% to +0.00% | as_expected |
| payer_conversion | n/a | n/a | n/a | n/a | not_readable |
| net_revenue_usd | 5.78571 | 5.14286 | -11.11% | -205.56% to +25.19% | as_expected |
| arpdau | 0.922449 | 1.03058 | +11.72% | -244.63% to +43.13% | as_expected |
| event_participation_rate | n/a | n/a | n/a | n/a | not_readable |

## Assumptions and uncertainty

Each KPI's baseline is its weekday profile over the 56 days before the release (whole weeks); the band is the profile times one plus or minus 0.95 coverage of the day-to-day noise of those weeks, and the interval of a change comes from a seeded moving-block bootstrap of the same noise (2,000 draws of 7-day blocks, seed 42). A weekday profile with constant relative noise is wrong when the weeks before trended or the noise has heavy tails.

On synthetic series with no change at all, in the nearest cell of the studies (8 weeks, 28 days, noise 40%), the band held 94.6% of the days (nominal 95%) and a breach was shown on 6.4% of series at a 3% tolerance. These are rates of synthetic series, not of this data.

9 KPIs were read, each with its own 95% interval and none adjusted for the number of them: some intervals will miss. An interval is for one look; reading the same data again tomorrow is another look, and REL-012 is the rule meant for daily reading.

REL-010: other releases fall in the window; the change cannot be read as the release's alone.

REL-013: the mix of players changed; the change cannot be read as the release's alone.

A tolerance is a registered share of the baseline level; the half-width of a KPI's interval is the size of change the weeks before could not have shown.

## Data-quality qualification

- REL-005: A KPI's baseline cannot be read as a relative change: `d1_retention`, `payer_conversion`, `event_participation_rate`
- REL-016: Days were left out because they are not yet final: `d7_retention`
- REL-017: The review is interim: `d7_retention`

## Reproducibility

- Spec: `season_11_update_2026_04` - `Season 11 update (upgrade costs +28%, event rewards -20%)`
- Spec fingerprint: sha256:ea8a01753b9f21151e76b091c33e8a12345751d5281c0e4f4cc10c0435ec1af9
- Release: `config_002`
- Export files (SHA-256 of the bytes):
  - kpi_catalogue.yaml: 33dbe5ccfd9bdb57b4a797cfe1393b15e727fc44f82dea274804ba0ee6832ae0
  - kpi_daily.csv: 021eab03e2fa9e1ea4e45f51d5a24ef522bc4f7838107945c3e1782704964391
  - release_calendar.csv: 22633e5f1dc5b46293d91d87ebdef3236d2735577a8665d471bdb9e58d097766
- Export taken: 2026-04-30T00:00:00Z (command line)
- Referee: 0.1.0, report version 1

Reproduce it with `python -m referee review-release SPEC EXPORT_DIR --release-id=config_002 --as-of 2026-04-30T00:00:00Z --format memo`, SPEC being the spec with the fingerprint above and EXPORT_DIR the folder whose files carry these hashes. The memo holds no timestamp, host or path: the same inputs reviewed by the same Referee on one machine give the same bytes.
