import json,hashlib
from sympy.ntheory.modular import crt
d=json.load(open('r34.json'));o=d['cases'][0]['observations'][0]['json']
F=o['frames'];sets=[(f['tick'],set(map(tuple,f['points']))) for f in F];x0,y0=o['anchored_position'];print(len(F),o['genuine_detections'])
pos=lambda x0,v,a,t:x0+v*t+a*t*(t-1)//2
res=[]
V=range(o['velocity_bounds'][0],o['velocity_bounds'][1]+1);A=range(o['acceleration_bounds'][0],o['acceleration_bounds'][1]+1)
for vx in V:
  for ax in A:
    xs=[pos(x0,vx,ax,t) for t,_ in sets]
    for vy in V:
      for ay in A:
        if all((xs[i],pos(y0,vy,ay,t)) in S for i,(t,S) in enumerate(sets)): res.append((vx,vy,ax,ay))
print(res)
vx,vy,ax,ay=res[0]
a1=f'{x0},{y0},{vx},{vy},{ax},{ay}|'+';'.join(f'{pos(x0,vx,ax,t)},{pos(y0,vy,ay,t)}' for t,_ in sorted(sets))
o=d['cases'][1]['observations'][0]['json'];rs=[];ms=[]
for p,s,P,a,b,qt,ct in o['rows']:
    c=[v for v in range(p) if (v*v-s*v+P)%p==0 and (a*v*v+b*v)%p==qt and (v**3+3*v+5)%p==ct]
    if len(c)==1: rs.append(c[0]);ms.append(p)
    else: print(p,c)
v=int(crt(ms,rs)[0]);a2=str(v);print(v<2**105,hashlib.sha256(a2.encode()).hexdigest()==o['answer_sha256'])
open('ans34.txt','w').write(a1+'\n'+a2)
