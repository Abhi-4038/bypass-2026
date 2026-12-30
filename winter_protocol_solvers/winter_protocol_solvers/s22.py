import json,hashlib,random
from fractions import Fraction as F
from sympy import Matrix,Rational
d=json.load(open('r22.json'));o=d['cases'][0]['observations'][0]['json'];C=[(x,y,F(u),F(v)) for x,y,u,v in o['control']];print(len(C))
def fit(S):
    rows=[];rhs=[]
    for x,y,u,v in S:
        rows.append([x,y,1,0,0,0,-u*x,-u*y]);rhs.append(101*u)
        rows.append([0,0,0,x,y,1,-v*x,-v*y]);rhs.append(101*v)
    M=Matrix(rows)
    if M.det()==0: return None
    return list(M.LUsolve(Matrix(rhs)))
def ap(h,x,y):
    den=h[6]*x+h[7]*y+101;return ((h[0]*x+h[1]*y+h[2])/den,(h[3]*x+h[4]*y+h[5])/den)
random.seed(3)
while True:
    h=fit(random.sample(C,4))
    if h is None: continue
    h=[F(int(Rational(v).p),int(Rational(v).q)) for v in h]
    good=sum(ap(h,x,y)==(u,v) for x,y,u,v in C)
    if good>=len(C)-5: break
ph=tuple(F(s) for s in o['photograph'])
a1=[f'{x},{y}' for x in range(1,12) for y in range(1,12) if ap(h,x,y)==ph][0];print(a1,hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];n=o['vertices'];W=o['diagonal_cost']
B={}
for i in range(n-1): B[(i,i+1)]=(0,())
for L in range(2,n):
    for i in range(n-L):
        j=i+L;best=None
        for k in range(i+1,j):
            dg=[]
            if k-i>1: dg.append((i,k))
            if j-k>1: dg.append((k,j))
            c=B[(i,k)][0]+B[(k,j)][0]+sum(W[a][b] for a,b in dg)
            lst=tuple(sorted(B[(i,k)][1]+B[(k,j)][1]+tuple(dg)))
            if best is None or (c,lst)<best: best=(c,lst)
        B[(i,j)]=best
c,l=B[(0,n-1)];assert len(l)==n-3
a2=f'{c}|'+','.join(f'{a}-{b}' for a,b in l);print(a2[:100])
open('ans22.txt','w').write(a1+'\n'+a2)
