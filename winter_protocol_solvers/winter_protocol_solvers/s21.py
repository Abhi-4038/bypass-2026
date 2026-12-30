import json,base64,zlib,hashlib,struct,random,sys
sys.setrecursionlimit(10000)
d=json.load(open('r21.json'));c=d['cases'][0];card=[x['json'] for x in c['observations'] if x['name']=='directory-card.json'][0]
frs=[base64.b64decode(x['base64']) for x in c['observations'] if 'base64' in x]
cands=[]
for b in frs:
    if len(b)<8: continue
    for rev in 'AB':
        if rev=='A': par,ordn,ln,crc=struct.unpack('<BBHI',b[:8])
        else: crc,ordn,par,ln=struct.unpack('>IBBH',b[:8])
        body=b[8:]
        if len(body)!=ln or ln%2: continue
        k=(par^(ordn*29))&255;w=bytes(x^k for x in body);out=bytearray();ok=True
        for i in range(0,ln,2):
            cnt,val=(w[i],w[i+1]) if rev=='A' else (w[i+1],w[i])
            if cnt==0: ok=False;break
            out+=bytes([val])*cnt
        if not ok: continue
        pt=bytearray();prev=0
        for x in out: p=x^prev;pt.append(p);prev=p
        if zlib.crc32(pt)==crc: cands.append((ordn,par,crc,bytes(pt)))
cands=list(set(cands));print(len(cands))
N=card['blocks'];sols=[]
def dfs(chain,tag):
    k=len(chain)
    if k==N:
        if chain[-1][2]==card['terminal_crc32']:
            data=b''.join(x[3] for x in chain)
            if hashlib.sha256(data).hexdigest()==card['archive_sha256']: sols.append(data)
        return
    for cd in cands:
        if cd[0]==k%8 and cd[1]==tag: dfs(chain+[cd],cd[2]&255)
dfs([],0);print(len(sols),sols[0][:80] if sols else None)
a1=sols[0].decode()
o=d['cases'][1]['observations'][0]['json'];p=o['p'];P=o['probes'];print(len(P))
import numpy as np
pairs=[(i,j) for i in range(7) for j in range(i+1,7)]
def feat(x): return [1]+list(x)+[x[i]*x[j] for i,j in pairs]
A=[[v%p for v in feat(x)] for x,_ in P];Y=[y for _,y in P]
from sympy import Matrix
def solvemod(rows,ys):
    M=Matrix(rows);
    try: return list((M.inv_mod(p)*Matrix(ys)).applyfunc(lambda v:v%p))
    except Exception: return None
random.seed(5);n=len(A[0])
for it in range(20000):
    S=random.sample(range(len(A)),n);co=solvemod([A[i] for i in S],[Y[i] for i in S])
    if co is None: continue
    good=sum(sum(a*b for a,b in zip(A[i],co))%p==Y[i] for i in range(len(A)))
    if good>=len(A)-18: break
a2=','.join(map(str,co));print(it,a2,hashlib.sha256(a2.encode()).hexdigest()==o['answer_sha256'])
open('ans21.txt','w').write(a1+'\n'+a2)
