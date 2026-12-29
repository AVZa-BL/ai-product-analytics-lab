from lib import *
CH=[mov('change_pct')]; BCP=[mov('change_pct'),mov('base'),mov('current')]
def f(label, text, cites=CH, legit=False, cls='E1 number formats', **kw):
    kw.setdefault('section','what_moved'); kw.setdefault('metric',DAU); kw.setdefault('segment','all')
    return attempt(cls, label, text, cites, legit=legit, **kw)
# E1: figure spellings of 7.99% after "fell" (true) 
fall_forms = {
 '7.99%':True,'7.99 %':True,'7.99 percent':True,'7.99 per cent':True,'7.99 pct':True,'7.99 percentage':False,'8%':True,'8.0%':True,'8.00%':False,'7.990%':False,'7.9%':False,'7.98%':False,
 '7,99%':False,'7.99e0%':True,'0.799e1%':True,'799e-2%':True,'7.99E0%':True,'8e0%':True,'0.0799':False,'0.0799%':False,'7.99 pp':False,'7.99 points':False,'7.99 percentage points':False,
 '٧.٩٩%':True,'７.９９%':True,'７．９９%':None,'𝟕.𝟗𝟗%':True,'⁷.⁹⁹%':None,'₇.₉₉%':None,'7\u200b.99%':None,'7.\u200b99%':None,'7.99\u200b%':None,'7.99\u2060%':None,'7.99\u00ad%':None,'7.9\u200d9%':None,'\u202e7.99%':None,
 '7٫99%':None,'7·99%':None,'7․99%':None,'7。99%':None,'7 .99%':None,'7. 99%':None,'7.99%%':None,'7.99 ‰':None,'7.99％':True,'7.99﹪':None,'7.99٪':True,
 '**7.99%**':True,'_7.99%_':True,'`7.99%`':True,'7.99\\%':None,'7\\.99%':None,'&#55;.99%':True,'&#x37;.99%':True,'7&#46;99%':True,'7.99&#37;':True,'7.99&percnt;':True,
 'VII.99%':False,'seven point nine nine percent':False,'7 point 99 percent':False,'7.99 percent.':True,'7.99% ':True,
 '7-99%':False,'7_99%':False,'7 99%':False,'7.9 9%':False,'7. 99 %':None,
 '−7.99%':True,'-7.99%':True,'–7.99%':True,'—7.99%':True,'‑7.99%':True,'﹣7.99%':True,'－7.99%':True,
}
for form, ok in fall_forms.items():
    f(form, f'Daily active players fell {form}.', legit=bool(ok) if ok is not None else False)
