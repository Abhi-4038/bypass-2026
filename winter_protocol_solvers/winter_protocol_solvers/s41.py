import json,hashlib,random,itertools,math
from collections import defaultdict
from fractions import Fraction as F
from sympy import Matrix
d=json.load(open('r41.json'));o=d['cases'][0]['observations'][0]['json']
ch=defaultdict(list)
for c,t,l in o['tie_points']: ch[c].append((t,l))
fit={}
for c,pts in ch.items():
    best=None
    for tri in itertools.combinations(pts,3):
        M=Matrix([[t*t,t,1] for t,_ in tri])
        if M.det()==0: continue
        co=M.LUsolve(Matrix([l for _,l in tri]))
        if not all(v.is_integer for v in co) or co[0]<=0: continue
        co=tuple(int(v) for v in co);s=sum(co[0]*t*t+co[1]*t+co[2]==l for t,l in pts)
        if best is None or s>best[0]: best=(s,co)
    fit[c]=best[1]
res=[]
for c,l in o['targets']:
    a,b,cc=fit[c];sols=[t for t in [(-b+s*math.isqrt(b*b-4*a*(cc-l)))//(2*a) for s in (1,-1)] if 0<=t<100000 and a*t*t+b*t+cc==l]
    assert len(set(sols))==1,(c,sols);res.append(sols[0])
a1=','.join(map(str,res));print(a1,hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];p=o['p'];P=o['probes'];n=6;random.seed(0)
while True:
    S=random.sample(P,n+1)
    X=Matrix([x+[1] for x,_ in S])
    try: Mx=(X.inv_mod(p)*Matrix([y for _,y in S])).applyfunc(lambda v:v%p)
    except Exception: continue
    good=sum(list((Matrix([x+[1]])*Mx).applyfunc(lambda v:v%p))==y for x,y in P)
    if good>=len(P)-5: break
A=Mx[:n,:].T;b=Mx[n,:].T;Ai=A.inv_mod(p)
msg=b''.join(bytes(list((Ai*(Matrix(t)-b)).applyfunc(lambda v:v%p))) for t in o['target']).rstrip(b'\0')
print(msg,hashlib.sha256(msg).hexdigest()==o['answer_sha256'])
open('ans41.txt','w').write(a1+'\n'+msg.decode())
