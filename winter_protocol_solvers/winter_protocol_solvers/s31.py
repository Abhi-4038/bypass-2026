import json,itertools,heapq,random
from collections import Counter
from fractions import Fraction as Fr
d=json.load(open('r31.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']}
cp=ob['control-points.json'];sv=ob['surveys.json']
frames=sorted({t['frame'] for t in cp['ties']})
SP=[]
for perm in ((0,1),(1,0)):
    for sx in (1,-1):
        for sy in (1,-1): SP.append((perm,sx,sy))
def app(T,l):
    (perm,sx,sy),s,tx,ty=T;return (s*sx*l[perm[0]]+tx,s*sy*l[perm[1]]+ty)
cands={}
for f in frames:
    ts=[t for t in cp['ties'] if t['frame']==f];cl=[]
    for sp in SP:
        for s in cp['scales']:
            cn=Counter()
            for t in ts:
                g=app((sp,s,0,0),t['local']);cn[(t['global'][0]-g[0],t['global'][1]-g[1])]+=1
            for (tx,ty),k in cn.items():
                if k>=cp['valid_per_frame']: cl.append(((sp,s,tx,ty),k))
    cands[f]=cl;print(f,[(x[1]) for x in cl])
def beacon(G):
    cnt=Counter();random.seed(0)
    for _ in range(6000):
        a,b,cc=random.sample(G,3)
        lin=lambda p,q:(2*(q[1]-p[1]),2*(q[2]-p[2]),p[3]-q[3]+q[1]**2-p[1]**2+q[2]**2-p[2]**2)
        e1=lin(a,b);e2=lin(a,cc);det=e1[0]*e2[1]-e1[1]*e2[0]
        if det==0: continue
        x=Fr(e1[2]*e2[1]-e1[1]*e2[2],det);y=Fr(e1[0]*e2[2]-e1[2]*e2[0],det)
        if x.denominator==1 and y.denominator==1 and abs(x)<=2048 and abs(y)<=2048: cnt[(int(x),int(y))]+=1
    out=[]
    for (x,y),_ in cnt.most_common(5):
        ok=[g[0] for g in G if (g[1]-x)**2+(g[2]-y)**2==g[3]];out.append((len(ok),x,y,ok))
    return out
for combo in itertools.product(*[cands[f] for f in frames]):
    T=dict(zip(frames,[x[0] for x in combo]))
    G=[(s['id'],)+app(T[s['frame']],s['local'])+(s['square_range'],) for s in sv['stations']]
    for k,x,y,ok in beacon(G):
        if k==sv['valid_ranges']:
            badc=[t['id'] for t in cp['ties'] if app(T[t['frame']],t['local'])!=tuple(t['global'])]
            a1=f'{x},{y}|'+','.join(sorted(badc))+'|'+','.join(sorted(g[0] for g in G if g[0] not in ok));print(a1)
open('a31a.txt','w').write(a1)
