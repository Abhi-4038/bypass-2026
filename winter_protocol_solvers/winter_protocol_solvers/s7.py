import json,hashlib,base64,zlib,struct
d=json.load(open('r7.json'))
o=d['cases'][0]['observations'][0]['json'];B=o['base'];Hh=len(B);Ww=len(B[0]);mv=o['moves'];ob=o['observations']
dirs=[(0,-1),(1,0),(0,1),(-1,0)]
maps=[]
for r in range(4):
    for f in (False,True):
        m=[]
        for s in range(4):
            dx,dy=dirs[(s+r)%4]
            if f: dx=-dx
            m.append((dx,dy))
        maps.append(m)
sols=set()
for m in maps:
  for y in range(Hh):
    for x in range(Ww):
      cx,cy=x,y;bad=int(B[cy][cx]!=ob[0]);okk=True
      for i,s in enumerate(mv):
          cx+=m[s][0];cy+=m[s][1]
          if not(0<=cx<Ww and 0<=cy<Hh): okk=False;break
          bad+=B[cy][cx]!=ob[i+1]
      if okk and bad==7: sols.add(f'{x},{y}|{cx},{cy}')
for s in sols: print(s,hashlib.sha256(s.encode()).hexdigest()==o['answer_sha256'])
a1=[s for s in sols if hashlib.sha256(s.encode()).hexdigest()==o['answer_sha256']][0]
c=d['cases'][1];card=[x['json'] for x in c['observations'] if x['name']=='card.json'][0]
fr=[]
for x in c['observations']:
    if 'base64' not in x: continue
    b=base64.b64decode(x['base64'])
    if len(b)<12: continue
    seq,par,ln,crc=struct.unpack('>HIHI',b[:12]);body=b[12:]
    if len(body)!=ln: continue
    k=(par^(seq*41))&255;prev=0;pt=bytearray()
    for ch in body:
        p=ch^prev^k;pt.append(p);prev=p
    if zlib.crc32(pt)!=crc: continue
    fr.append((seq,par,crc,bytes(pt)))
fr=sorted(set(fr));print([(a,b,c,len(p)) for a,b,c,p in fr])
# chain
chain=[];pc=0;s=0
while True:
    nx=[f for f in fr if f[0]==s and f[1]==pc]
    if not nx: break
    assert len({f[3] for f in nx})==1
    chain.append(nx[0][3]);pc=nx[0][2];s+=1
st=b''.join(chain);print(len(st),pc==card['terminal_crc'],hashlib.sha256(st).hexdigest()==card['archive_sha256'])
a2=st[256:256+48].decode();print(a1,a2)
open('ans7.txt','w').write(a1+'\n'+a2)
