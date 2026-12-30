import json,hashlib
d=json.load(open('r37.json'));o=d['cases'][0]['observations'][0]['json'];p=o['p']
lg={};v=1
for e in range(65536): lg.setdefault(v,e);v=v*3%p
es=[lg[y] for _,y in o['calibration']]
msg=bytes(pow(t,pow(es[j%8],-1,65536),p) for j,t in enumerate(o['target']));print(msg,hashlib.sha256(msg).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];cal=o['calibration'];ev=o['events']
devs=sorted({c['device'] for c in cal});par={}
for dv in devs:
    C=[c for c in cal if c['device']==dv];S=[]
    for g in o['gain_options']:
        for per in range(o['step_period_bounds'][0],o['step_period_bounds'][1]+1):
            from collections import Counter
            cn=Counter(c['raw']-g*c['reference']-c['reference']//per for c in C)
            for b,k in cn.items():
                if k==len(C)-o['bad_per_device'] and o['bias_bounds'][0]<=b<=o['bias_bounds'][1]: S.append((g,b,per))
    assert len(S)==1,(dv,S);par[dv]=S[0]
def inv(dv,raw):
    g,b,per=par[dv];lo,hi=-10**7,10**8
    while lo<hi:
        m=(lo+hi)//2
        if g*m+b+m//per<raw: lo=m+1
        else: hi=m
    assert g*lo+b+lo//per==raw;return lo
ts=sorted((inv(e['device'],e['raw']),e['id']) for e in ev);assert len({t for t,_ in ts})==len(ts)
a2=','.join(i for _,i in ts)+'|'+';'.join(f'{dv}:{g},{b},{per}' for dv,(g,b,per) in sorted(par.items()))
open('ans37.txt','w').write(msg.decode()+'\n'+a2)
