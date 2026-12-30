import json,hashlib,itertools
d=json.load(open('r4.json'))
o=d['cases'][0]['observations'][0]['json']
p={a:b for _,a,b in o['probes']};print(len(p))
inv={b:a for a,b in p.items()}
a1=','.join(str(inv[t]) for t in o['target']);print(a1,hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];B=o['bases'];n=len(B)
def digs(v):
    r=[]
    for b in B: r.append(v%b);v//=b
    return r
# exported[j]=true[perm[j]]
cand=[set(range(n)) for _ in range(n)]
for v,e in o['probes']:
    t=digs(v)
    for j in range(n): cand[j]&={i for i in range(n) if t[i]==e[j]}
print(cand)
perm=[next(iter(c)) for c in cand]
tr=[0]*n
for j in range(n): tr[perm[j]]=o['target'][j]
v=0
for i in reversed(range(n)): v=v*B[i]+tr[i]
a2=str(v);print(a2,hashlib.sha256(a2.encode()).hexdigest()==o['answer_sha256'])
open('ans4.txt','w').write(a1+'\n'+a2)
