import json
from collections import defaultdict
d=json.load(open('r15.json'));o=d['cases'][0]['observations'][0]['json']
VS={'es':'future','ak':'past','um':'present'}
order={'past':('O','V','S'),'present':('S','O','V'),'future':('V','S','O')}
N=defaultdict(set);V=defaultdict(set)
def parse(u):
    w=u.split();vi=[i for i,x in enumerate(w) if not x.startswith(('qu','za'))]
    return w
for e in o['examples']:
    w=e['utterance'].split();s,sn,v,ob,on,t=e['gloss']
    roles=dict(zip(order[t],w))
    assert roles['S'].startswith('qu') and roles['O'].startswith('za') and roles['V'].endswith([k for k in VS if VS[k]==t][0]),(e)
    if s!='?': N[roles['S'][2:]].add((s,sn))
    if ob!='?': N[roles['O'][2:]].add((ob,on))
    if v!='?': V[roles['V'][:-2]].add(v)
print([k for k,v in N.items() if len(v)>1],[k for k,v in V.items() if len(v)>1])
out=[];miss=[]
for q in o['queries']:
    w=q.split();vw=[x for x in w if not x.startswith(('qu','za'))]
    if len(vw)!=1: print('?',q)
    vw=vw[0];t=VS[vw[-2:]]
    roles=dict(zip(order[t],w))
    g=[]
    for r in 'S':pass
    def nn(x):
        k=x[2:]
        if k in N: return next(iter(N[k]))
        miss.append(x);return ('?','?')
    s=nn(roles['S']);ob=nn(roles['O']);v=next(iter(V[vw[:-2]])) if vw[:-2] in V else (miss.append(vw) or '?')
    out.append('-'.join([s[0],s[1],v,ob[0],ob[1],t]))
print(miss);print(out)
open('a15a.txt','w').write('|'.join(out))
