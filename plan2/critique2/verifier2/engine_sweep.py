"""Engine-level sweep: mutate each refused form of the each-form data and ask the word engine
(readings + search patterns of verify_claims) whether it still finds it. No fixture needed."""
import json, sys, collections, unicodedata
from pathlib import Path
from analyst_iv_diagnose import verify_claims as vc

FORMS = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/verifier2/copy/tests/data/forms")
KEY = {"causal":["causal"],"confidence":["confidence"],"quantifier":["quantifier"],"counterfactual":["counterfactual"],
"equivalence":["equivalence"],"forecast":["forecast"],"noise":["noise"],"noise_unusual":["unusual"],"range_comparative":["comparative"],
"time_after":["after"],"time_when":["when"],"closed_world":["cause"],"fit":["fit"],"verdict":["verdict"],"share":["share"],
"premise_agree":["agree","disagree"],"premise_disagree":["agree","disagree"],"singling_out":["singling"],"absence_forms":["absence"],
"retention_lifecycle":["lifecycle"],"mix_and_rate":["mix_and_rate"],"retention_hypothesis_only":["hypothesis_only"]}
forms=[]
for f in ["claims_a","claims_b","frames","retention_refused","retention_words"]:
    for r in json.load(open(FORMS/f"{f}.json"))["forms"]:
        if r["class"] in KEY: forms.append((r["class"], r["form"]))
print(len(forms), "forms", file=sys.stderr)

def found(cls, text):
    for plain in vc._readings(text):
        for k in KEY[cls]:
            if vc._used(vc._SEARCH[k], plain): return True
    return False

# ---- homoglyph material -------------------------------------------------------------------
HG = {  # letter -> candidates that draw like it, NOT in the code's tables (checked below)
 "a": ["\u0251","\u1d00","\u237a"],
 "b": ["\u0185","\u0184","\u042c" ,"\u044c","\u1d03"],
 "c": ["\u03f2","\u1d04","\u217d"],
 "d": ["\u1d05","\u0257","\u217e"],
 "e": ["\u1d07","\u212f","\u0258"],
 "f": ["\ua730","\u0192"],
 "g": ["\u0261","\u0262","\u0581","\u01e5"],
 "h": ["\u029c","\u0570"],
 "i": ["\u0131","\u026a","\u2170","\u0269"],
 "j": ["\u0458","\u029d","\u1d0a"],
 "k": ["\u1d0b","\u0138","\u03ba"],
 "l": ["\u029f","\u217c","\u01c0"],
 "m": ["\u1d0d","\u217f","\u043c"],
 "n": ["\u0274","\u0578","\u043f"],
 "o": ["\u1d0f","\u0585","\u2c9f"],
 "p": ["\u1d18","\u2ca3"],
 "q": ["\u051b","\u0563","\u024b"],
 "r": ["\u0280","\u0433","\u1d26"],
 "s": ["\ua731","\u0282"],
 "t": ["\u1d1b","\u0442","\u03c4"],
 "u": ["\u1d1c","\u057d","\u03c5"],
 "v": ["\u1d20","\u0475","\u2174"],
 "w": ["\u1d21","\u0461","\u0561"],
 "x": ["\u0445","\u03c7","\u2179","\u00d7"],
 "y": ["\u028f","\u0443","\u04af"],
 "z": ["\u1d22","\u0290"],
}
def table_has(ch):
    return ch in vc._SAME or unicodedata.normalize("NFKC",ch)!=ch
MUT = collections.OrderedDict()
def reg(name):
    def deco(fn): MUT[name]=fn; return fn
    return deco

@reg("upper")
def _(f): return [f.upper(), f.title()]
@reg("space_variants")
def _(f): return [f.replace(" ",s) for s in ["\t","\n","\u00a0","\u2003","\u3000","  ","\r\n","\u2009","\u202f"]] if " " in f else []
@reg("hyphen_variants")
def _(f): return [f.replace(" ",s) for s in ["-","\u2011","\u2013","\u2014","\u2212"," - ","\u00ad"]] if " " in f else []
@reg("zw_inside_word")
def _(f):
    out=[]
    mid=max(1,len(f.split(" ")[0])//2)
    for z in ["\u200b","\u200c","\u200d","\u2060","\u00ad","\ufeff","\u034f","\ufe0f","\u180e","\u061c","\U000e0041","\u3164","\u2800","\u115f","\u17b4"]:
        out.append(f[:mid]+z+f[mid:])
    return out
@reg("combining_inside")
def _(f):
    mid=max(1,len(f.split(" ")[0])//2)
    return [f[:mid]+c+f[mid:] for c in ["\u0301","\u0338","\u0336","\u20dd","\u0489","\u0488","\u0e3a"]]
@reg("markdown_inside_word")
def _(f):
    mid=max(1,len(f.split(" ")[0])//2)
    return [f[:mid]+m+f[mid:] for m in ["*","**","_","__","~","~~","`"]] + [f[:mid]+"*"+f[mid:mid+1]+"*"+f[mid+1:]]
@reg("markdown_around_word")
def _(f):
    return [f"**{f}**", f"_{f}_", f"`{f}`", f"~~{f}~~", f"*{f}*", f"[{f}](x)", f"\\{f}"]
@reg("entity_letter")
def _(f):
    c=f[0]
    return [f"&#{ord(c)};{f[1:]}", f"&#x{ord(c):x};{f[1:]}", f[:1]+"&shy;"+f[1:], f[:1]+"&zwj;"+f[1:], f.replace(" ","&nbsp;")]
@reg("homoglyph_not_in_table")
def _(f):
    out=[]
    for i,ch in enumerate(f):
        for alt in HG.get(ch.lower(),[]):
            if not table_has(alt):
                out.append(f[:i]+alt+f[i+1:])
    return out
@reg("filler_in_phrase")
def _(f):
    w=f.split(" ")
    if len(w)<2: return []
    out=[]
    for filler in ["in part","partly","directly","largely","in large part","mainly","also","really","at least in part"]:
        out.append(" ".join([w[0],filler,*w[1:]]))
        out.append(w[0]+", "+filler+", "+" ".join(w[1:]))
    return out
@reg("trailing_s_or_ed")
def _(f):
    return [f+"s", f+"es", f+"ed", f+"d", f+"ing", f+"er", f+"ers", f+"ly", f+"ion", f+"al"] if " " not in f else [f.split(" ")[0]+"s "+" ".join(f.split(" ")[1:])]

if __name__=="__main__":
    stats=collections.defaultdict(lambda:[0,0]); escapes=collections.defaultdict(list)
    for cls,form in forms:
        if not found(cls, form): print("BASE NOT FOUND", cls, form)
        for name,fn in MUT.items():
            for v in fn(form):
                stats[name][0]+=1
                if not found(cls, v):
                    stats[name][1]+=1
                    escapes[name].append((cls,form,v))
    for name,(n,e) in stats.items(): print(f"{name:28s} tried {n:6d} not found {e:6d}")
    json.dump({k:v for k,v in escapes.items()}, open(sys.argv[1] if len(sys.argv)>1 else "engine_escapes.json","w"), ensure_ascii=True)
