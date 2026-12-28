from lib import *
R=[rg("current"),rg("n"),lk("m")]
probe("cbj-tiny-ok","ok","The change of -7.99% cannot be judged: history too short, with 2 earlier changes.",R,section="range",fixture="tiny")
probe("cbj-tiny-plain","ok","The change cannot be judged: history too short.",[rg("n"),lk("m")],section="range",fixture="tiny")
probe("cbj-full-n12","D8","The change of -7.99% cannot be judged: history too short, with 12 earlier changes.",R,section="range")
probe("cbj-short-n4-larger","D8","The change of -7.99% is larger than all 4 earlier changes, measured from the median of the 4 and this change, 0.49%; the smallest p this check can give with 4 earlier changes is 0.2000.",[rg("current"),rg("n"),rg("median"),rg("p_min"),lk("m")],section="range",fixture="short")
probe("cbj-short-n4-cbj","refuse","The change of -7.99% cannot be judged: history too short, with 4 earlier changes.",R,section="range",fixture="short")
probe("cbj-no-n-cite","refuse","The change of -7.99% cannot be judged: history too short.",[rg("current"),lk("m")],section="range",fixture="tiny")
probe("tiny-larger","D8","The change of -7.99% is larger than all 2 earlier changes, measured from the median of the 2 and this change, 0.49%; the smallest p this check can give with 2 earlier changes is 0.3333.",[rg("current"),rg("n"),rg("median"),rg("p_min"),lk("m")],section="range",fixture="tiny")
probe("tiny-onset","refuse","The fall starts on 2026-11-25.",[rg("onset")],section="range",fixture="tiny")
# unusual at p_min just above/below p_min_act (0.1)
register("p0.10",puts=[P(rg("p_min"),"0.1000",0.1),P(rg("n"),"9",9.0)])
register("p0.11",puts=[P(rg("p_min"),"0.1100",0.11),P(rg("n"),"8",8.0)])
for fx,exp in [("p0.10","ok"),("p0.11","D8")]:
    n="9" if fx=="p0.10" else "8"; p="0.1000" if fx=="p0.10" else "0.1100"
    probe("unusual-"+fx,exp,f"The change of -7.99% is larger than all {n} earlier changes, measured from the median of the {n} and this change, 0.49%, and is unusual: the smallest p this check can give is {p}.",[rg("current"),rg("n"),rg("median"),rg("p_min"),lk("m")],section="range",fixture=fx)
