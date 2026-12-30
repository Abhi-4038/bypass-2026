import json,random,itertools,hashlib
from collections import Counter
from fractions import Fraction as F
from sympy import Matrix
d=json.load(open('r24.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']}
cal=ob['calibration.json'];A=ob['instrument-a.json'];B=ob['instrument-b.json'];print(len(A['rows']),len(B['rows']))
pc=Counter()
for fp in cal['feature_pairs']:
    pos={v:i for i,v in enumerate(fp['canonical'])};pc[tuple(pos.get(v,-1) for v in fp['sensor_b'])]+=1
perm=pc.most_common(1)[0][0];print(pc.most_common(2))
q=cal['quantum'];gb=[]
for g in cal['gain_options']:
    for b in range(cal['bias_bounds'][0],cal['bias_bounds'][1]+1):
        bad=sum(((g*r['level']+b)//q)*q!=r['reading'] for r in cal['gain_calibration'])
        if bad==cal['gain_faults']: gb.append((g,b))
print(gb)
rowsA=A['rows'];random.seed(1);models=Counter()
import numpy as np
XA=np.array([[1]+r['features'] for r in rowsA],float);YA=np.array([r['reading'] for r in rowsA],float)
for it in range(200000):
    S=random.sample(range(len(rowsA)),9)
    try: co=np.linalg.solve(XA[S],YA[S])
    except Exception: continue
    ci=np.round(co)
    if np.abs(co-ci).max()>1e-6 or np.abs(ci).max()>27: continue
    co=tuple(int(v) for v in ci)
    if co in models: continue
    models[co]=int((np.abs(XA@ci-YA)<0.5).sum())
    if len(models)>=2: break
print(models)
model=lambda co,f:sum(a*b for a,b in zip(co,[1]+f))
for co,sup in models.items():
    if len(rowsA)-sup!=A['bad_count']: continue
    for g,b in gb:
        badB=[]
        for r in B['rows']:
            f=[0]*8
            for j in range(8): f[perm[j]]=r['features'][j]
            if ((g*model(co,f)+b)//q)*q!=r['reading']: badB.append(r['id'])
        print(co,g,b,len(badB))
        if len(badB)==B['bad_count']:
            badA=[r['id'] for r in rowsA if model(co,r['features'])!=r['reading']]
            a1=','.join(map(str,co))+'|'+','.join(map(str,perm))+f'|{g},{b}|'+','.join(sorted(badA+badB))
print(a1[:200])
o=d['cases'][1]['observations'][0]['json'];R=o['rays']
def inter(r1,r2):
    p1,d1=map(Matrix,(r1[1],r1[2]));p2,d2=map(Matrix,(r2[1],r2[2]))
    M=Matrix.hstack(d1,-d2);rhs=p2-p1
    try: sol=(M.T*M).inv()*M.T*rhs
    except Exception: return None
    t,s=sol
    pt=p1+t*d1
    if pt!=p2+s*d2 or t<=0 or s<=0: return None
    return tuple(pt)
cnt=Counter()
for r1,r2 in itertools.combinations(R,2):
    x=inter(r1,r2)
    if x: cnt[x]+=1
print(cnt.most_common(3))
for pt,_ in cnt.most_common(2):
    P=Matrix(pt);on=[]
    for r in R:
        v=P-Matrix(r[1]);dd=Matrix(r[2])
        if v.cross(dd)==Matrix([0,0,0]) and v.dot(dd)>0: on.append(r[0])
    print(pt,len(on))
    if len(on)==18:
        a2=','.join(str(int(v)) for v in pt)+'|'+','.join(sorted(r[0] for r in R if r[0] not in on))
print(hashlib.sha256(a2.encode()).hexdigest()==o['answer_sha256'])
open('ans24.txt','w').write(a1+'\n'+a2)
