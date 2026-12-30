import json,base64,io,wave,numpy as np,zlib,itertools
d=json.load(open('r19.json'));c=d['cases'][0];ob={x['name']:x for x in c['observations']};card=ob['terminal-card.json']['json']
def rw(n):
    w=wave.open(io.BytesIO(base64.b64decode(ob[n]['base64'])));return w.getframerate(),w.getnchannels(),np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
fr,ch,T=rw('training.wav');fr,ch2,X=rw('recording.wav');print(fr,ch,ch2,len(T),len(X),len(T)/32,len(T)/32/640)
cand=np.array(card['nominal_frequency_candidates'])
def spec(seg,fs):
    t=np.arange(len(seg));return np.array([abs(np.dot(seg,np.exp(-2j*np.pi*q*t/fr))) for q in fs])
for f in (0.975,1/0.975):
    tot=0
    for k in range(3):
        sp=spec(T[k*624:(k+1)*624],cand/f);srt=np.sort(sp)[::-1];print(f,np.argsort(sp)[::-1][:3],(srt[:3]/srt[0]).round(3))
f=0.975;fs=cand/f;book={}
for k,sym in enumerate(card['training_symbols']):
    sp=spec(T[k*624:(k+1)*624],fs);a,b=sorted(np.argsort(sp)[::-1][:2]);book[sym]=(a,b)
assert len(set(book.values()))==32
inv={v:k for k,v in book.items()}
al=card['alphabet'];N=6+64+7
def dec(s,first,delta,n):
    pos=s;out='';sc=0
    for k in range(n):
        L=624+(delta if (k+first)%2 else 0);sp=spec(X[pos:pos+L],fs);pos+=L
        a,b=sorted(np.argsort(sp)[::-1][:2]);out+=inv.get((a,b),'?')
    return out
res=[]
for delta in card['actual_duration_delta_candidates']:
    for first in (0,1):
        for s in range(0,601,4):
            if dec(s,first,delta,6)==card['sync']: res.append((delta,first,s))
print(res[:20])
for delta,first,s0 in res:
    for s in range(s0-4,s0+5):
        o=dec(s,first,delta,N);msg=o[6:70];v=0
        for ch in o[70:]: v=v*32+al.index(ch) if ch in al else -1
        if v==zlib.crc32(msg.encode()):
            a1=msg+'|'+','.join(f'{cand[book[x][0]]}/{cand[book[x][1]]}' for x in al);print(a1);open('a19a.txt','w').write(a1);raise SystemExit
