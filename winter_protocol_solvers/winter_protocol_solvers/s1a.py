import json,hashlib
d=json.load(open('r1.json'));o=d['cases'][0]['observations'][0]['json'];P=257
inv=lambda v:pow(v,P-2,P)
def run(a,b,S,xs):
    out=[]
    for x in xs:
        y=(a*x+b+S)%P;out.append(y);S=(3*S+5*x+y)%P
    return out
pr=o['probes']
for a in range(1,P):
  x,y=pr[0]; c=(y[0]-a*x[0])%P
  for S in range(P):
    b=(c-S)%P
    if b==0: continue
    if all(run(a,b,S,xx)==yy for xx,yy in pr):
      xs=[];St=S
      for y in o['target']:
        x=(y-b-St)*inv(a)%P;xs.append(x);St=(3*St+5*x+y)%P
      m=bytes(xs);print(a,b,S,m,hashlib.sha256(m).hexdigest()==o['answer_sha256'])
