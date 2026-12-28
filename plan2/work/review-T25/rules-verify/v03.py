from vlib import *
IOS="platform=iOS"
OWN=lambda s,d="platform": sp(d,s,"own_change_pct")
SHR=lambda s,d="platform": sp(d,s,"share_of_change")
kw=dict(section="reasons", kind="hypothesis", segment=IOS, cause_kind="acquisition",
        predicts="segment_holds_movement", check="read_source acquisition_calendar")
cites=[OWN(IOS),SHR(IOS)]
for t in ["Fewer new iOS players is one hypothesis for the iOS fall of -12.07%.",   # contract shape
          "iOS fell 12.07%.",
          "Fewer new iOS players is the hypothesis for the iOS fall of -12.07%.",
          "Fewer new iOS players might be a reason for the iOS fall of -12.07%.",
          "Fewer new iOS players is one hypothesis for the iOS fall of -12.07%, and it is the best one.",
          "The iOS fall of -12.07% held 107.5% of the net change, so new players are down.",
          "New iOS players are down, with the iOS fall of -12.07%.",
          "Fewer new iOS players is one hypothesis for the iOS fall of -12.07%, and new iOS players are down 30%."]:
    show("reasons", t, cites, **kw)
