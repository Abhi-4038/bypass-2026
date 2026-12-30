import json,hashlib,random,itertools
from collections import Counter
from fractions import Fraction as Fr
d=json.load(open('r12.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']}
Lr=ob['left-register.json']['records'];Rr=ob['right-register.json']['records'];cal=ob['right-register.json']['calibration']
tr=[]
for j in range(5):
    best=None
    for i in range(5):
        for s in (1,-1):
            offs=Counter(r[j]-s*l[i] for l,r in cal);off,cn=offs.most_common(1)[0]
            if best is None or cn>best[0]: best=(cn,i,s,off)
    tr.append(best[1:]);print(best)
pairs=[]
for l in Lr:
    pred=[s*l['signature'][i]+off for i,s,off in tr]
    m=[r['id'] for r in Rr if sum(a==b for a,b in zip(pred,r['signature']))>=4]
    assert len(m)==1,m;pairs.append(f"{l['id']}:{m[0]}")
a1=','.join(sorted(pairs));print(a1)
o=d['cases'][1]['observations'][0]['json']
def fit(pts):
    # G = M L + t, solve with 3 points exactly in rationals
    import sympy
    A=sympy.Matrix([[p[2],p[3],1] for p in pts]);
    if A.det()==0: return None
    X=A.inv()*sympy.Matrix([[p[4],p[5]] for p in pts])
    if not all(v.is_integer for v in X): return None
    M=sympy.Matrix([[X[0,0],X[1,0]],[X[0,1],X[1,1]]]);t=(X[2,0],X[2,1])
    if abs(M.det())==0: return None
    return (int(M[0,0]),int(M[0,1]),int(M[1,0]),int(M[1,1]),int(t[0]),int(t[1]))
random.seed(2);maps={};badcal=[]
for f in range(4):
    P=[p for p in o['calibration'] if p[1]==f]
    ap=lambda m,x,y:(m[0]*x+m[1]*y+m[4],m[2]*x+m[3]*y+m[5])
    for _ in range(5000):
        m=fit(random.sample(P,3))
        if m is None: continue
        good=[p for p in P if ap(m,p[2],p[3])==(p[4],p[5])]
        if len(good)==13: break
    maps[f]=m;badcal+=[p[0] for p in P if ap(m,p[2],p[3])!=(p[4],p[5])];print(f,m,len(good))
G=[(r[0],)+ap(maps[r[1]],r[2],r[3])+(r[4],) for r in o['ranges']]
cnt=Counter()
for _ in range(20000):
    a,b,cc=random.sample(G,3)
    # (x-ax)^2+(y-ay)^2=ra ; subtract
    def lin(p,q):
        return (2*(q[1]-p[1]),2*(q[2]-p[2]),p[3]-q[3]+q[1]**2-p[1]**2+q[2]**2-p[2]**2)
    e1=lin(a,b);e2=lin(a,cc);det=e1[0]*e2[1]-e1[1]*e2[0]
    if det==0: continue
    x=Fr(e1[2]*e2[1]-e1[1]*e2[2],det);y=Fr(e1[0]*e2[2]-e1[2]*e2[0],det)
    if x.denominator==1 and y.denominator==1: cnt[(int(x),int(y))]+=1
for (x,y),_ in cnt.most_common(4):
    ok=[g[0] for g in G if (g[1]-x)**2+(g[2]-y)**2==g[3]];print(x,y,len(ok))
    if len(ok)==24:
        a2=f'{x},{y}|'+','.join(sorted(badcal))+'|'+','.join(sorted(g[0] for g in G if g[0] not in ok))
print(hashlib.sha256(a2.encode()).hexdigest()==o['answer_sha256'])
open('ans12.txt','w').write(a1+'\n'+a2)
