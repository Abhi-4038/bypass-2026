import json,zlib,hashlib
from fractions import Fraction as F
from sympy import Poly,symbols,GF
d=json.load(open('r36.json'));o=d['cases'][0]['observations'][0]['json']
al=o['alphabet'];w=o['weights'];T=sum(w);x=F(int(o['tag_hex'],16),2**o['denominator_power'])
lo,hi=F(0),F(1);out=''
cum=[0]
for v in w: cum.append(cum[-1]+v)
for _ in range(o['length']):
    r=(x-lo)/(hi-lo)
    k=max(i for i in range(len(w)) if F(cum[i],T)<=r)
    out+=al[k];lo,hi=lo+(hi-lo)*F(cum[k],T),lo+(hi-lo)*F(cum[k+1],T)
print(out,zlib.crc32(out.encode())==o['crc32'])
o=d['cases'][1]['observations'][0]['json'];p=o['p'];co=o['coefficients']
X=symbols('x');P=Poly(list(reversed(co)),X,modulus=p)
from sympy import factor_list
fl=P.factor_list()[1];roots=sorted((-int(f.all_coeffs()[1]))%p for f,_ in fl)
a2=','.join(map(str,roots));print(a2,hashlib.sha256(a2.encode()).hexdigest()==o['answer_sha256'])
open('ans36.txt','w').write(out+'\n'+a2)
