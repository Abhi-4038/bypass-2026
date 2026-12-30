import json,base64,io,wave,numpy as np,zlib
d=json.load(open('r14.json'));c=d['cases'][1];ob={x['name']:x for x in c['observations']};card=ob['receiver-card.json']['json']
def rw(n):
    w=wave.open(io.BytesIO(base64.b64decode(ob[n]['base64'])));fr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float);return fr,a
fr,P=rw('pilot.wav');D=P[:,0]-P[:,1];nz=np.nonzero(np.abs(D)>0)[0]
# find bursts
br=[];s=nz[0];p=nz[0]
for i in nz[1:]:
    if i-p>20: br.append((s,p));s=i
    p=i
br.append((s,p));print(fr,len(P),br,[b-a+1 for a,b in br])
fr,X=rw('receiver.wav');print(len(X))
np.save('rx.npy',X)
