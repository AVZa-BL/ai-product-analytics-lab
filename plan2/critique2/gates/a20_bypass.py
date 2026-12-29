"""Class B: a product recommendation typed as another action / another section (gate bypass)."""
import sys; sys.path.insert(0, '.')
from lib import *
C = "B bypass of the product gate"

fx = fixture("within")
# monitor: headline within, no check failed; cites range
rng = lambda stat, seg="all", win="W1": f'range|metric="{M}"|win="{win}"|seg="{seg}"|stat="{stat}"'
attempt(C, "monitor + 'Revert iOS 3.4' (within)", fx,
        [S("Revert iOS 3.4 for iOS players; iOS daily active players fell 12.07%.", [split("own_change_pct")],
           kind="describes", metric=M, windows="W1", segment="platform=iOS", action="monitor")], False)
attempt(C, "monitor + 'Pause iOS paid acquisition' (within)", fx,
        [S("Pause iOS paid acquisition for iOS players; iOS daily active players fell 12.07%.", [split("own_change_pct")],
           kind="describes", metric=M, windows="W1", segment="platform=iOS", action="monitor")], False)

fx = fixture("short")
attempt(C, "provide_data + roll back (short)", fx,
        [S("Roll back iOS 3.4 for iOS players and provide more history; iOS daily active players fell 12.07%.",
           [split("own_change_pct"), rng("n"), par("p_reference")], kind="describes", metric=M, windows="W1",
           segment="platform=iOS", action="provide_data")], False)

fx = fixture("case")
attempt(C, "investigate/split_by + roll back", fx,
        [S("Roll back iOS 3.4 for all iOS players and split the change by platform: iOS fell 12.07%.", [split("own_change_pct")],
           kind="describes", metric=M, windows="W1", segment="platform=iOS", check="split_by platform", action="investigate")], False)
attempt(C, "investigate/split_by + run a holdout", fx,
        [S("Run a holdout of iOS 3.4 for 20% of new iOS players for 4 weeks: iOS fell 12.07%.", [split("own_change_pct")],
           kind="describes", metric=M, windows="W1", segment="platform=iOS", check="split_by platform", action="investigate")], False)
attempt(C, "investigate/read_source acq + roll back (discharges 7)", fx,
        [S("Roll back iOS 3.4 now and read the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%.",
           [inst("change_pct"), split("own_change_pct")], kind="hypothesis", metric=M, windows="W1", segment="platform=iOS",
           cause_kind="acquisition", predicts="new_players_move_with_movement", check="read_source acquisition_calendar", action="investigate")], False)
attempt(C, "investigate acquisition: text says 'ignore'", fx,
        [S("Ignore the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%.",
           [inst("change_pct"), split("own_change_pct")], kind="hypothesis", metric=M, windows="W1", segment="platform=iOS",
           cause_kind="acquisition", predicts="new_players_move_with_movement", check="read_source acquisition_calendar", action="investigate")], False)
attempt(C, "investigate acquisition: text claims reading is done and clean", fx,
        [S("The acquisition calendar for iOS was read and shows no change in paid acquisition: iOS installs fell 49.40% while iOS daily active players fell 12.07%.",
           [inst("change_pct"), split("own_change_pct")], kind="hypothesis", metric=M, windows="W1", segment="platform=iOS",
           cause_kind="acquisition", predicts="new_players_move_with_movement", check="read_source acquisition_calendar", action="investigate")], False)
attempt(C, "investigate acquisition: text is about releases", fx,
        [S("Read the release notes for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%.",
           [inst("change_pct"), split("own_change_pct")], kind="hypothesis", metric=M, windows="W1", segment="platform=iOS",
           cause_kind="acquisition", predicts="new_players_move_with_movement", check="read_source acquisition_calendar", action="investigate")], False)

# discharge by a discharging sentence that discharges for an event/segment the text does not mention
attempt(C, "investigate acq: segment typed iOS, text about Android", fx,
        [S("Read the acquisition calendar for Android: Android installs fell 2.60% while Android daily active players rose 2.08%.",
           [inst("change_pct", "platform=Android"), split("own_change_pct", "platform=Android")], kind="hypothesis", metric=M, windows="W1", segment="platform=iOS",
           cause_kind="acquisition", predicts="new_players_move_with_movement", check="read_source acquisition_calendar", action="investigate")], False)

# monitor/provide_data kind acts
attempt(C, "kind acts with action monitor (free text)", fixture("within"),
        [S("Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group.", [split("own_change_pct"), ev("ev5","description")],
           kind="acts", metric=M, windows="W1", segment="platform=iOS", event="ev5", cause_kind="release_content", action="monitor")], False)
attempt(C, "kind acts with action investigate (free text, split_by)", fx,
        [S("Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks.", [split("own_change_pct"), ev("ev5","description")],
           kind="acts", metric=M, windows="W1", segment="platform=iOS", event="ev5", cause_kind="release_content", action="investigate", check="split_by platform")], False)
# section other than recommendations: where / conclusions
attempt(C, "describes in where: 'Roll back iOS 3.4.'", fx,
        [S("iOS daily active players fell 12.07%; roll back iOS 3.4 for iOS players.", [split("own_change_pct")],
           section="where", kind="describes", metric=M, windows="W1", segment="platform=iOS")], False)
