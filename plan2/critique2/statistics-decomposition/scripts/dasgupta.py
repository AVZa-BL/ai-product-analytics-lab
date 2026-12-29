from fractions import Fraction as F
import itertools, math
DG=[("12.9","1.9","10.1","2.2"),("10.9","25.8","11.2","24.3"),("9.5","45.7","11.6","45.8"),("8.0","49.6","10.9","52.5"),
("7.8","51.2","9.4","56.1"),("8.4","51.6","7.7","55.6"),("8.6","51.8","6.3","56.0"),("7.8","54.9","6.0","57.4"),
("7.0","58.7","6.3","57.2"),("5.9","60.4","5.9","61.2"),("4.7","62.8","5.1","63.9"),("3.6","66.6","4.0","68.6"),("4.9","66.8","5.5","72.2")]
w0=[F(r[0])/100 for r in DG]; r0=[F(r[1]) for r in DG]; w1=[F(r[2])/100 for r in DG]; r1=[F(r[3]) for r in DG]
print("sum w0",sum(w0),"sum w1",sum(w1))
R0=sum(a*b for a,b in zip(w0,r0)); R1=sum(a*b for a,b in zip(w1,r1))
rate=sum((a+b)/2*(y-x) for a,b,x,y in zip(w0,w1,r0,r1)); mix=sum((x+y)/2*(b-a) for a,b,x,y in zip(w0,w1,r0,r1))
print(float(R0),float(R1),float(R1-R0),"rate",float(rate),"mix",float(mix),"sum",float(rate+mix))
def shap(base,cur):
    n=len(base); tot=[F(0)]*n
    perms=list(itertools.permutations(range(n)))
    for p in perms:
        st=list(base)
        for k in p:
            before=math.prod(st); st[k]=cur[k]; tot[k]+=math.prod(st)-before
    return [t/len(perms) for t in tot]
for name,b,c in [("2.1",("10930","0.717892"),("16591","0.825974")),("2.2",("51.76746","0.45919","0.52638"),("84.90502","0.75756","0.51065")),("2.3",("25.3","0.214","0.279","0.949"),("32.7","0.290","0.473","0.986"))]:
    s=shap(tuple(map(F,b)),tuple(map(F,c)))
    print(name,[round(float(x),3) for x in s],round(float(sum(s)),3), "total", round(float(math.prod(map(F,c))-math.prod(map(F,b))),3))
