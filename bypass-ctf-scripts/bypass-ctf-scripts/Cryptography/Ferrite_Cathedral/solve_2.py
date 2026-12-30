import json,sys,struct,zlib,hashlib
from itertools import combinations,permutations,product
from collections import Counter
d=json.load(open(sys.argv[1])); p=65539
inv=lambda a:pow(a,-1,p)
def aff(c,a,b):
    C=Counter()
    for r,q in combinations(c,2):
        m=(r[b]-q[b])*inv(r[a]-q[a])%p; C[m,(r[b]-m*r[a])%p]+=1
    return C.most_common(1)[0][0]
def solve(A,n):
    A=[r[:] for r in A]; piv=[]; r=0
    for c in range(n):
        k=next((k for k in range(r,len(A)) if A[k][c]%p),None)

53
        if k is None: continue
        A[r],A[k]=A[k],A[r]; z=inv(A[r][c]); A[r]=[v*z%p for v in A[r]]
        for k in range(len(A)):
            if k!=r and A[k][c]: f=A[k][c]; A[k]=[(v-f*w)%p for v,w in zip(A[k],A[r])]
        piv.append(c); r+=1
    if any(row[n]%p for row in A[r:]): return None
    x=[0]*n
    for i,c in enumerate(piv): x[c]=A[i][n]
    return x
def ev(P,x):
    r=0
    for c in reversed(P): r=(r*x+c)%p
    return r
def divmodp(a,b):
    a=a[:]; q=[0]*(len(a)-len(b)+1); z=inv(b[-1])
    for i in range(len(q)-1,-1,-1):
        q[i]=a[i+len(b)-1]*z%p
        for j,c in enumerate(b): a[i+j]=(a[i+j]-q[i]*c)%p
    return q,a
def bw(pts,deg):
    e=(len(pts)-deg-1)//2
    A=[[pow(x,i,p) for i in range(deg+e+1)]+[-y*pow(x,i,p)%p for i in range(e)]+[y*pow(x,e,
p)%p] for x,y in pts]
    s=solve(A,deg+2*e+1)
    if s is None: return None
    q,r=divmodp(s[:deg+e+1],s[deg+e+1:]+[1])
    if any(r): return None
    return q,sum(ev(q,x)==y for x,y in pts)
res=[]
for s in d['streams']:
    t2x=aff(s['calibration'],1,0); e2y=aff(s['calibration'],3,2)
    f=lambda m,v:(m[0]*v+m[1])%p
    S=[(f(t2x,t),f(e2y,a)) for t,a,b in s['samples']]; Q=[(f(t2x,t),f(e2y,b)) for t,a,b in s
['samples']]
    print(len({x for x,_ in S}))
    bs,bq=bw(S,9),bw(Q,18); print(bs,bq)
    if not(bs and bq): continue
    S,Q=bs[0],bq[0]
    D=[0]*19
    for i,a in enumerate(S):
        for j,b in enumerate(S): D[i+j]=(D[i+j]+a*b)%p
    D=[(a-4*b)%p for a,b in zip(D,Q)]
    lead=D[18]; rt=pow(lead,(p+1)//4,p); print('sq',rt*rt%p==lead)
    R=[0]*10; R[9]=rt
    for k in range(17,8,-1):
        acc=sum(R[i]*R[k-i] for i in range(k-9+1,9) )%p
        R[k-9]=(D[k]-acc)*inv(2*rt)%p
    chk=[sum(R[i]*R[k-i] for i in range(10) if 0<=k-i<10)%p for k in range(19)]; print('sqrt
ok',chk==D)
    h=inv(2); res.append(([(a+b)*h%p for a,b in zip(S,R)],[(a-b)*h%p for a,b in zip(S,R)]));
print(res[-1])
json.dump(res,open('/tmp/res.json','w'))

54
Appendix C: packing and first decryption
import json,struct,zlib,hashlib,sys
from itertools import permutations
r=[q for s in json.load(open('/tmp/res.json')) for q in s]
for o in permutations(range(4)):
    b=b''.join(struct.pack('>10H',*r[i]) for i in o)
    n=struct.unpack('>H',b[:2])[0]
    if n<75 and zlib.crc32(b[2:2+n])==struct.unpack('>I',b[2+n:6+n])[0]: disp=b[2:2+n];print
(o,disp)
d=json.load(open(sys.argv[1]))
e=bytes.fromhex(d['archive']['entries'][0])
k=hashlib.shake_256(b'FC'+struct.pack('>I',1)+disp).digest(len(e))
out=zlib.decompress(bytes(a^b for a,b in zip(e,k))); print(out.decode())
Appendix D: Berlekamp–Welch and the polynomial split
(from solvers.py)
def bw(pts,deg,p,e=None):
    if e is None: e=(len(pts)-deg-1)//2
    for ee in range(e,-1,-1):
        A=[[pow(x,i,p) for i in range(deg+ee+1)]+[(-y*pow(x,i,p))%p for i in range(ee)]+[y*p
ow(x,ee,p)%p] for x,y in pts]
        r=solve(A,deg+2*ee+1,p)
        if r is None: continue
        s=r[0]; q,rem=dm(s[:deg+ee+1],s[deg+ee+1:]+[1],p)
        if rem: continue
        if sum(ev(q,x,p)==y%p for x,y in pts)>=len(pts)-e: return q
    raise Exception('bw fail')
def affvote(pairs,p):
    C=Counter()
    for r,q in combinations(pairs,2):
        if (r[0]-q[0])%p==0: continue
        m=(r[1]-q[1])*pow(r[0]-q[0],-1,p)%p; C[m,(r[1]-m*r[0])%p]+=1
    return C.most_common(1)[0][0]
def findprime(tests,lo,hi,faults):
    D=[a*b+c-r for a,b,c,r in tests]
    for q in range(lo,hi+1):
        if isprime(q) and sum(x%q==0 for x in D)==len(D)-faults: return q
def sqrtmod(a,p):
    from sympy.ntheory import sqrt_mod
    return sqrt_mod(a,p)
def polysqrt(D,p):
    n=(len(D)-1)//2; rt=sqrtmod(D[-1],p); R=[0]*(n+1); R[n]=rt
    for k in range(2*n-1,n-1,-1):
        acc=sum(R[i]*R[k-i] for i in range(k-n+1,n))%p
        R[k-n]=(D[k]-acc)*pow(2*rt,-1,p)%p
    assert mul(R,R,p)==norm(D); return R
def split(Sm,Pr,p):
    D=sub(mul(Sm,Sm,p),[4*v%p for v in Pr],p); R=polysqrt(D,p); h=pow(2,-1,p)
    A=[(a+b)*h%p for a,b in zip(Sm+[0]*20,R+[0]*20)][:len(Sm)]; B=[(a-b)*h%p for a,b in zip
(Sm+[0]*20,R+[0]*20)][:len(Sm)]

55
    return sorted([A,B])
The full solver file (about 1,500 lines, one function per puzzle type) is attached alongside this
PDF.
