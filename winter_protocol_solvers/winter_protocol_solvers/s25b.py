import json,hashlib
from collections import Counter
d=json.load(open('r25.json'));o=d['cases'][1]['observations'][0]['json'];q=251;P=o['probes']
print(len(P),[len(x) for x in P[0]])
best=None
for a in range(q):
    for per in range(5,11):
        bad=0;k=[]
        for r in range(per):
            cn=Counter()
            for m,c in P:
                for i in range(1,len(m)):
                    if i%per==r: cn[(c[i]-a*c[i-1]-m[i])%q]+=1
            v,cc=cn.most_common(1)[0];k.append(v);bad+=sum(cn.values())-cc
        if best is None or bad<best[0]: best=(bad,a,per,k)
bad,a,per,k=best;print(best)
iv=Counter((pow(a,-1,q)*(c[0]-m[0]-k[0]))%q for m,c in P).most_common(1)[0][0]
prev=iv;out=[]
for i,c in enumerate(o['target']):
    out.append((c-k[i%per]-a*prev)%q);prev=c
msg=bytes(out);print(msg,hashlib.sha256(msg).hexdigest()==o['answer_sha256'])
open('a25b.txt','w').write(msg.decode())
