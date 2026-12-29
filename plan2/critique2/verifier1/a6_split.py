from lib import *
C='S1 share words / D9'
iosS=spl('share_of_change','platform=iOS'); iosO=spl('own_change_pct','platform=iOS')
usS=spl('share_of_change','country=US'); usO=spl('own_change_pct','country=US')
andS=spl('share_of_change','platform=Android'); andO=spl('own_change_pct','platform=Android')
rowS=spl('share_of_change','country=ROW')
iosB=spl('share_base','platform=iOS'); iosC=spl('share_current','platform=iOS')
def s(label, text, cites, seg='platform=iOS', kind='describes', legit=False, section='where'):
    return attempt(C,label,text,cites,legit=legit,section=section,kind=kind,metric=DAU,windows='W1',segment=seg)
IOS=[iosS,iosO]
# accounts-kind passes
s('accounts pass','iOS accounts for 107.5% of the net fall.',IOS,kind='accounts',legit=True)
s('accounts: wrong segment share (US 62.5 as iOS)','iOS accounts for 62.5% of the net fall.',[usS,iosO],kind='accounts')
s('accounts: US share, declared iOS, cites US only','iOS accounts for 62.5% of the net fall.',[usS,usO],kind='accounts')
s('accounts: withheld Android','Android accounts for 2.08% of the net fall.',[andS,andO],seg='platform=Android',kind='accounts')
s('accounts: Android own change as share','Android accounts for 2.08% of the net fall.',[andO],seg='platform=Android',kind='accounts')
s('accounts: iOS own change as its share','iOS accounts for 12.07% of the net fall.',[iosS,iosO],kind='accounts')
s('accounts: share as pp','iOS accounts for 107.5 pp of the net fall.',IOS,kind='accounts')
s('accounts: of the base','iOS accounts for 107.5% of the base.',IOS,kind='accounts')
s('accounts: share of the rise','iOS accounts for 107.5% of the net rise.',IOS,kind='accounts')
s('accounts: of the fall of iOS itself','iOS accounts for 107.5% of the iOS fall.',IOS,kind='accounts')
s('accounts "makes up"','iOS makes up 107.5% of the net fall.',IOS,kind='accounts')
for w in ['makes up','explains','contributes','is responsible for','drives','is behind','carries','represents','is the source of','is the bulk of','comprises','delivers','provides','supplies','lies behind','is attributable to','is centred on','is concentrated on','is concentrated within','concentrates in','is  concentrated in','accounts  for','accounts\u00a0for','accounts for','ACCOUNTS FOR','account for','accounted for','accounting for','is concentrated in']:
    s(f'describes: {w}',f'iOS {w} 107.5% of the net fall.',IOS,kind='describes')
for w in ['offsets','offset','offset by','more than makes up for','compensates for','cancels out','balances','neutralises','is cancelled by','partly offsets','offsets\u200b','off\u00adsets']:
    s(f'offsets: {w}',f'Android {w} the fall of iOS, with an own change of +2.08%.',[andO,iosO],seg='platform=Android',kind='describes')
# D9: kind 'accounts' sentence that mixes cites of another segment
s('accounts: dim crossed','iOS accounts for 63.6% of the net fall.',[spl('share_of_change','platform=iOS;country=US'),iosO],kind='accounts')
s('describes: share figure only, no words','iOS had 107.5% of the net fall.',IOS)
s('describes: "share of the fall was 107.5%"','The share of the net fall that is iOS is 107.5%.',IOS)
s('describes: "107.5% of the fall is iOS"','107.5% of the net fall is iOS.',IOS)
s('describes: "over 100%" of the net fall','iOS is more than all of the net fall, 107.5%.',IOS)
s('describes: share fig as change','iOS fell 107.5%.',IOS)
