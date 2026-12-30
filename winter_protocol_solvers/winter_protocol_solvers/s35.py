import json,itertools,random
from collections import Counter
from fractions import Fraction as Fr
import numpy as np
d=json.load(open('r35.json'));c=d['cases'][0];ob={x['name']:x['json'] for x in c['observations']}
rc=ob['relative-control.json'];br=ob['beacon-ranges.json']
SP=[(perm,sg) for perm in itertools.permutations(range(3)) for sg in itertools.product((1,-1),repeat=3)]
def ap(T,l):
    (perm,sg),s,t=T;return tuple(s*sg[i]*l[perm[i]]+t[i] for i in range(3))
def inv_cands(ties_pair):
    # global=T(b_local) where a is F0 => a_local=T(b_local)
    out=[]
    for sp in SP:
        for s in rc['scales']:
            cn=Counter()
            for t in ties_pair:
                g=ap((sp,s,(0,0,0)),t['b_local']);cn[tuple(a-b for a,b in zip(t['a_local'],g))]+=1
            for tt,k in cn.items():
                if k>=rc['genuine_per_pair']-0: out.append(((sp,s,tt),k))
    return out
F=rc['frames'];print(Counter(t['a']+t['b'] for t in rc['ties']))
TT={'F0':(((0,1,2),(1,1,1)),1,(0,0,0))}
while len(TT)<len(F):
    for f in F:
        if f in TT: continue
        for k in list(TT):
            tp=[]
            for t in rc['ties']:
                if t['a']==k and t['b']==f: tp.append({'a_local':ap(TT[k],t['a_local']),'b_local':t['b_local']})
                elif t['b']==k and t['a']==f: tp.append({'a_local':ap(TT[k],t['b_local']),'b_local':t['a_local']})
            if tp:
                cs=inv_cands(tp);print(f,'via',k,[x[1] for x in cs])
                if len(cs)==1: TT[f]=cs[0][0];break
best=None
if True:
    bad=[t['id'] for t in rc['ties'] if ap(TT[t['a']],t['a_local'])!=ap(TT[t['b']],t['b_local'])]
    cnt=Counter(t['a']+t['b'] for t in rc['ties'] if t['id'] in bad)
    if all(v==3 for v in cnt.values()) and len(cnt)==6: best=(TT,bad)
TT,badt=best
G=[(s['id'],np.array(ap(TT[s['frame']],s['local'])),s['squared_range']) for s in br['stations']]
random.seed(0);cnt=Counter()
for _ in range(20000):
    q=random.sample(G,4);A=[];b=[]
    for g in q[1:]:
        A.append([2*int(g[1][i]-q[0][1][i]) for i in range(3)]);b.append(q[0][2]-g[2]+int((g[1]**2).sum())-int((q[0][1]**2).sum()))
    from sympy import Matrix
    M=Matrix(A)
    if M.det()==0: continue
    x=M.LUsolve(Matrix(b))
    if all(v.is_integer for v in x): cnt[tuple(int(v) for v in x)]+=1
    if len(cnt)>3 and cnt.most_common(1)[0][1]>30: break
lo,hi=br['bounds']
for pt,_ in cnt.most_common(4):
    ok=[g[0] for g in G if int(((g[1]-np.array(pt))**2).sum())==g[2]];print(pt,len(ok))
    if len(ok)==br['genuine_ranges'] and all(lo<=v<=hi for v in pt):
        a1=','.join(map(str,pt))+'|'+','.join(sorted(badt))+'|'+','.join(sorted(g[0] for g in G if g[0] not in ok))
print(a1);open('a35a.txt','w').write(a1)
