import json,hashlib
from functools import lru_cache
d=json.load(open('r45.json'));o=d['cases'][0]['observations'][0]['json'];src={}
for st,r,fr in o['records']:
    for i in range(16):
        g=(st+(i+r)%16)%101
        assert src.get(g,fr[i])==fr[i];src[g]=fr[i]
a1=','.join(str(src[i]) for i in o['indices']);print(hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];C=o['costs'];n=len(C);pre=o['precedence'];full=(1<<n)-1
need=[0]*n
for a,b in pre: need[b]|=1<<a
INF=10**9
@lru_cache(None)
def go(mask,u):
    if mask==full: return 0 if u==n-1 else INF
    best=INF
    for v in range(n):
        if mask>>v&1 or C[u][v] is None or (need[v]&mask)!=need[v]: continue
        if v==n-1 and mask|1<<v!=full: continue
        best=min(best,C[u][v]+go(mask|1<<v,v))
    return best
opt=go(1,0);mask=1;u=0;path=[0]
while mask!=full:
    for v in range(n):
        if mask>>v&1 or C[u][v] is None or (need[v]&mask)!=need[v]: continue
        if v==n-1 and mask|1<<v!=full: continue
        if C[u][v]+go(mask|1<<v,v)==go(mask,u): path.append(v);mask|=1<<v;u=v;break
a2=f'{opt}|'+','.join(map(str,path));print(a2)
open('ans45.txt','w').write(a1+'\n'+a2)
