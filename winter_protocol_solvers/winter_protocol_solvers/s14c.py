import json,numpy as np,zlib
d=json.load(open('r14.json'));card=[x for x in d['cases'][1]['observations'] if x['name']=='receiver-card.json'][0]['json']
X=np.load('rx.npy');Dd=X[:,0]-X[:,1];fr=8000;f=1.025
al=card['alphabet'];lo=[h/f for h in card['low_nominal_hz']];hi=[h/f for h in card['high_nominal_hz']]
durs=[656,820];nsym=6+48+7
def pw(seg,fq):
    t=np.arange(len(seg));return abs(np.dot(seg,np.exp(-2j*np.pi*fq*t/fr)))
def dec(s,first,n):
    out='';pos=s;sc=0
    for k in range(n):
        L=durs[(first+k)%2];seg=Dd[pos:pos+L];pos+=L
        a=[pw(seg,q) for q in lo];b=[pw(seg,q) for q in hi]
        out+=al[int(np.argmax(a))*8+int(np.argmax(b))];sc+=max(a)+max(b)
    return out,sc
best=[]
for first in (0,1):
    for s in range(0,1001,2):
        o,sc=dec(s,first,6)
        if o==card['sync']: best.append((sc,s,first))
best.sort(reverse=True);print(best[:5])
_,s0,fi=best[0]
for s in range(s0-3,s0+4):
    o,sc=dec(s,fi,nsym);msg=o[6:54];cr=o[54:]
    v=0
    for ch in cr: v=v*32+al.index(ch)
    print(s,o[:6],msg,v==zlib.crc32(msg.encode()))
