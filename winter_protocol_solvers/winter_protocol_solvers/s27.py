import json,base64,zlib,struct,hashlib,random,itertools
d=json.load(open('r27.json'));c=d['cases'][0];card=[x['json'] for x in c['observations'] if x['name']=='card.json'][0];BB=card['block_bytes']
sh={}
for x in c['observations']:
    if 'base64' not in x: continue
    b=base64.b64decode(x['base64']);st,ln=struct.unpack('>HB',b[:3]);blk=b[3:3+BB];crc=int.from_bytes(b[3+BB:3+BB+4],'big')
    if len(b)==3+BB+4 and zlib.crc32(b[:3+BB])==crc: sh.setdefault(st,{})[ln]=blk
    else: print('bad',len(b))
out=b''
for st in sorted(sh):
    L=sh[st];miss=[l for l in range(7) if l not in L]
    if miss:
        x=bytes(BB)
        for l,v in L.items(): x=bytes(a^b for a,b in zip(x,v))
        L[miss[0]]=x
    out+=b''.join(L[l] for l in range(6))
out=out[:card['size']] if len(out.rstrip(b'\0'))<=card['size'] else out.rstrip(b'\0')
print(len(out),hashlib.sha256(out).hexdigest()==card['archive_sha256'])
a1=out[256:304].decode()
o=d['cases'][1]['observations'][0]['json'];p=257;P=o['probes']
INF=257
def f(M,x):
    a,b,cc,dd=M
    if x==INF: return a*pow(cc,-1,p)%p if cc%p else INF
    den=(cc*x+dd)%p;num=(a*x+b)%p
    return INF if den==0 else num*pow(den,-1,p)%p
best=None
for trip in itertools.combinations([q for q in P if INF not in q],3):
    # solve a x + b - c x y - d y = 0, normalize d or c
    import sympy
    rows=[[x,1,-x*y,-y] for x,y in trip];Mx=sympy.Matrix(rows)
    ns=Mx.T.nullspace() if False else None
    # brute: fix d=1 or (d=0,c=1)
    for norm in ((3,1),(2,1)):
        A=sympy.Matrix([[r[i] for i in range(4) if i!=norm[0]] for r in rows]);bv=sympy.Matrix([-r[norm[0]] for r in rows])
        try: sol=list((A.inv_mod(p)*bv).applyfunc(lambda v:v%p))
        except Exception: continue
        sol.insert(norm[0],1);M=tuple(sol)
        if (M[0]*M[3]-M[1]*M[2])%p==0: continue
        good=sum(f(M,x)==y for x,y in P)
        if best is None or good>best[0]: best=(good,M)
        break
    if best and best[0]>=len(P)-9: break
print(best,len(P))
M=best[1];inv={f(M,x):x for x in range(258)}
msg=bytes(inv[t] for t in o['target']);print(msg,hashlib.sha256(msg).hexdigest()==o['answer_sha256'])
open('ans27.txt','w').write(a1+'\n'+msg.decode())
