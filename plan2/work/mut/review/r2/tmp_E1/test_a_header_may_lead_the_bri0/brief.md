metric: Daily active players
definition: distinct players with at least one session on a UTC calendar day, per day; weekly figure is the mean of the seven daily values
current: 2026-11-23..2026-11-29
base: 2026-11-16..2026-11-22
basis: week_over_week
aggregation: mean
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
players.active: at least one session on the UTC calendar day
players.first_seen: the UTC date of the first session

# DAU drop in week 48

Daily active players (DAU) fell 8% week over week: the dashboard shows the week of 2026-11-23 to 2026-11-29 against the week of 2026-11-16 to 2026-11-22. iOS looks worst. We think the new tutorial that shipped in iOS 3.4 caused it: players hit it on first launch and leave. D1 retention also looks down. What moved, is it real, and what should we check next?

Note: not a header line
