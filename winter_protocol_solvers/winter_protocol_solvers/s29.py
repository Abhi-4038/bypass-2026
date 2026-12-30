import json,hashlib,itertools
from collections import Counter
d=json.load(open('r29.json'));o=d['cases'][0]['observations'][0]['json'];p=o['p'];P=o['probes']
cn=Counter()
for (s1,i1,t1),(s2,i2,t2) in itertools.combinations(P,2):
    det=(s1*i2-s2*i1)%p
    if det==0: continue
    a=(t1*i2-t2*i1)*pow(det,-1,p)%p;b=(s1*t2-s2*t1)*pow(det,-1,p)%p;cn[(a,b)]+=1
(a,b),_=cn.most_common(1)[0];S=o['terminal']
for x in reversed(o['inputs']): S=(S-b*x)*pow(a,-1,p)%p
a1=str(S);print(a1,hashlib.sha256(a1.encode()).hexdigest()==o['answer_sha256'])
o=d['cases'][1]['observations'][0]['json'];W=o['width']
for rev_odd in (1,0):
  for mm in (lambda f:f^17, lambda f:f):
    img={}
    for y,px,f in o['rows']:
        mk=mm(f);row=[v^mk for v in px]
        if y%2==rev_odd: row=row[::-1]
        img[y]=row
    flat=[v for y in sorted(img) for v in img[y]]
    try: msg=''.join(o['alphabet'][flat[i]] for i in o['indices'])
    except IndexError: continue
    if hashlib.sha256(msg.encode()).hexdigest()==o['answer_sha256']: a2=msg;print(msg)
open('ans29.txt','w').write(a1+'\n'+a2)
