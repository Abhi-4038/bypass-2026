import json,hashlib,random
d=json.load(open('r10.json'));o=d['cases'][0]['observations'][0]['json'];p=o['p']
mp={((x*x+17*x+9)%p,(x**3+3*x)%p):x for x in range(1,101)}
pts=[(mp[(a,b)],y) for a,b,y in o['shares'] if (a,b) in mp];print(len(pts),len(o['shares']))
def interp(ps):
    # returns coeffs constant-first
    n=len(ps);co=[0]*n
    for i,(xi,yi) in enumerate(ps):
        num=[1];den=1
        for j,(xj,_) in enumerate(ps):
            if j==i: continue
            num=[( (num[k-1] if k>0 else 0) - xj*(num[k] if k<len(num) else 0))%p for k in range(len(num)+1)];den=den*(xi-xj)%p
        f=yi*pow(den,-1,p)%p
        for k in range(n): co[k]=(co[k]+f*num[k])%p
    return co
ev=lambda co,x: sum(c*pow(x,k,p) for k,c in enumerate(co))%p
random.seed(1)
while True:
    co=interp(random.sample(pts,12))
    if sum(ev(co,x)==y for x,y in pts)>=len(pts)-9: break
a1=','.join(map(str,co));print(a1,hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json']
for hiL in (True,False):
    F={};G={}
    sp=lambda w:(w>>4,w&15) if hiL else (w&15,w>>4)
    for a,b in o['probes']:
        L,R=sp(a);L2,R2=sp(b);F[R]=L^L2;G[L2]=R^R2
    if len(F)<16 or len(G)<16: print('incomplete',len(F),len(G))
    out=[]
    for c in o['target']:
        L2,R2=sp(c);R=R2^G[L2];L=L2^F[R];out.append((L<<4|R) if hiL else (R<<4|L))
    m=bytes(out);print(m,hashlib.sha256(m).hexdigest()==o['answer_sha256'])
    if hashlib.sha256(m).hexdigest()==o['answer_sha256']: a2=m.decode()
open('ans10.txt','w').write(a1+'\n'+a2)
