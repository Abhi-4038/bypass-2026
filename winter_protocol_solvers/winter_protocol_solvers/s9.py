import json,base64,io,zlib,itertools
import numpy as np
from PIL import Image
d=json.load(open('r9.json'));c=d['cases'][0];ob={x['name']:x for x in c['observations']};card=ob['plate-card.json']['json']
def img(n): return np.array(Image.open(io.BytesIO(base64.b64decode(ob[n]['base64']))).convert('RGB'))[:,:,::-1].astype(int) # BGR
frames=[]
for k in range(4):
    E=img(f'plate-{k}-exposed.bmp');R=img(f'plate-{k}-reference.bmp');H,W,_=R.shape
    pts=[list(map(tuple,np.argwhere((R==np.array(col)).all(2)))) for col in card['fiducial_bgr']]  # (row,col)
    for o in pts[0]:
        for a in pts[1]:
            u=(a[0]-o[0],a[1]-o[1])
            if not ((u[0]==0)!=(u[1]==0)): continue
            for vsign in (1,-1):
                v=(u[1]*vsign,-u[0]*vsign)
                b=(o[0]+v[0],o[1]+v[1])
                if b not in pts[2]: continue
                ok=all(0<=o[0]+x*u[0]+y*v[0]<H and 0<=o[1]+x*u[1]+y*v[1]<W for x in (0,15) for y in (0,15))
                if not ok: continue
                for cc in range(3):
                    bits=[]
                    for y in range(1,16):
                        for x in range(1,16):
                            r=o[0]+x*u[0]+y*v[0];q=o[1]+x*u[1]+y*v[1];ch=(x+2*y+cc)%3
                            bits.append((E[r,q,ch]^R[r,q,ch])&1)
                    by=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,208,8))
                    if zlib.crc32(by[:22])==int.from_bytes(by[22:26],'big'): frames.append((by[0],by[1],by[2:22]));print(k,o,u,v,cc,by[:22])
best=[]
for combo in itertools.permutations(frames,3):
    if [f[0] for f in combo]!=[0,1,2]: continue
    m=b''.join(f[2] for f in combo)
    if zlib.crc32(m)==card['combined_crc32']: best.append(m.decode())
print(best);a1=best[0]
o=d['cases'][1]['observations'][0]['json'];T=o['terminals'];n=len(T);S=o['symbols']
B={}
for i in range(n):
    for X in S: B[(i,i+1,X)]=(o['leaf_costs'][X][T[i]],f'{X}({T[i]})')
for L in range(2,n+1):
    for i in range(n-L+1):
        j=i+L
        for X,l,r,cst in o['rules']:
            for k in range(i+1,j):
                if (i,k,l) in B and (k,j,r) in B:
                    cand=(cst+B[(i,k,l)][0]+B[(k,j,r)][0],f'{X}({B[(i,k,l)][1]},{B[(k,j,r)][1]})')
                    if (i,j,X) not in B or cand<B[(i,j,X)]: B[(i,j,X)]=cand
r=B[(0,n,o['root'])];a2=f'{r[0]}|{r[1]}';print(a2)
open('ans9.txt','w').write(a1+'\n'+a2)
