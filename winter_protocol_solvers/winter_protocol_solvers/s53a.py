import json,hashlib,itertools
import numpy as np
d=json.load(open('r53.json'));o=d['cases'][0]['observations'][0]['json'];W=o['width'];P=o['probes'];print(len(P))
bit=lambda v,i:(v>>i)&1
def gf2solve(A,b):
    A=A.copy()%2;b=b.copy()%2;n=A.shape[1];r=0;piv=[]
    for c in range(n):
        pr=[i for i in range(r,len(A)) if A[i,c]]
        if not pr: continue
        A[[r,pr[0]]]=A[[pr[0],r]];b[[r,pr[0]]]=b[[pr[0],r]]
        for i in range(len(A)):
            if i!=r and A[i,c]: A[i]^=A[r];b[i]^=b[r]
        piv.append(c);r+=1
    if b[r:].any(): return None
    x=np.zeros(n,dtype=np.uint8)
    for i,c in enumerate(piv): x[c]=b[i]
    return x
model=[]
for i in range(W):
    X=np.array([[1]+[bit(x,j) for j in range(i)] for x,_ in P],dtype=np.uint8);y=np.array([bit(yv,i)^bit(x,i) for x,yv in P],dtype=np.uint8)
    if i<2: model.append((gf2solve(X,y),None));continue
    found=[]
    for j,k in itertools.combinations(range(i),2):
        z=y^np.array([bit(x,j)&bit(x,k) for x,_ in P],dtype=np.uint8);s=gf2solve(X,z)
        if s is not None: found.append((s,(j,k)))
    assert len(found)==1,(i,len(found));model.append(found[0])
out=b''
for t in o['target']:
    x=0
    for i in range(W):
        s,pr=model[i];v=bit(t,i)^int(s[0])
        for j in range(i): v^=int(s[j+1])&bit(x,j)
        if pr: v^=bit(x,pr[0])&bit(x,pr[1])
        x|=v<<i
    out+=x.to_bytes(3,'little')
msg=out.rstrip(b'\0');print(msg,hashlib.sha256(msg).hexdigest()==o['answer_sha256'])
open('a53a.txt','w').write(msg.decode())
