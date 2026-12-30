import json,base64,hashlib,itertools,zlib,struct
d=json.load(open('r33.json'));o=d['cases'][0]['observations'][0]['json']
T={(s,i):(out,nx) for s,i,out,nx in o['probes']}
st=0;inp=''
for out in o['target']:
    i=[i for (s,i),(oo,nx) in T.items() if s==st and oo==out];assert len(i)==1;inp+=str(i[0]);st=T[(st,i[0])][1]
print(hashlib.sha256(inp.encode()).hexdigest()==o['answer_sha256'])
c=d['cases'][1];card=[x['json'] for x in c['observations'] if x['name']=='rack-card.json'][0];p=card['field'];deg=card['degree']
G={}
for x in c['observations']:
    if 'base64' not in x: continue
    b=base64.b64decode(x['base64']);tag=b[:10].decode();xc=b[10];vals=struct.unpack('>20H',b[11:51])
    G.setdefault(tag,[]).append((x['name'].split('/')[-1].rsplit('.',1)[0],xc,vals))
def interp(pts):
    n=len(pts);co=[0]*n
    for i,(xi,yi) in enumerate(pts):
        num=[1];den=1
        for j,(xj,_) in enumerate(pts):
            if j==i: continue
            num=[((num[k-1] if k>0 else 0)-xj*(num[k] if k<len(num) else 0))%p for k in range(len(num)+1)];den=den*(xi-xj)%p
        f=yi*pow(den,-1,p)%p
        for k in range(n): co[k]=(co[k]+f*num[k])%p
    return co
ev=lambda co,x:sum(cc*pow(x,k,p) for k,cc in enumerate(co))%p
chunks={};bad=[]
for tag,sh in G.items():
    found=None
    for bp in itertools.combinations(range(len(sh)),2):
        good=[s for i,s in enumerate(sh) if i not in bp];cols=[]
        ok=True
        for j in range(20):
            co=interp([(s[1],s[2][j]) for s in good[:deg+1]])
            if any(ev(co,s[1])!=s[2][j] for s in good[deg+1:]): ok=False;break
            cols.append(co)
        if ok: found=(bp,cols);break
    bp,cols=found;bad+=[sh[i][0] for i in bp]
    raw=bytes(cols[j][k] for k in range(deg+1) for j in range(20))
    idx,ln=raw[0],raw[1];txt=raw[2:2+ln];crc=int.from_bytes(raw[2+ln:6+ln],'big')
    assert zlib.crc32(raw[:2+ln])==crc;chunks[idx]=txt.decode()
a2=''.join(chunks[k] for k in sorted(chunks))+'|'+','.join(sorted(bad));print(sorted(chunks),a2)
open('ans33.txt','w').write(inp+'\n'+a2)
