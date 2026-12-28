from vlib import *
c=[mv("change_pct")]
print("== R1-11 D2 vs D6 direction words")
for t in ["Daily active players decreased by 7.99%.","Daily active players declined 7.99%.","Daily active players fell 7.99%.",
          "Daily active players showed a fall of 7.99%.","Daily active players are 7.99% lower than in the base week.",
          "Daily active players fell by 7.99%, or 454.3 players.","Daily active players fell 7.99% (454.3 players a day).",
          "Daily active players fell 454.3, or 7.99%."]:
    show("D2dir", t, c+[mv("change")])
print("== R1-12 looks phrase without a range entry")
show("looks-norange","1 of 2 looks exceeded.",[lk("k"),lk("m")],section="range")
show("looks-range","1 of 2 looks exceeded.",[lk("k"),lk("m"),rg("current")],section="range")
