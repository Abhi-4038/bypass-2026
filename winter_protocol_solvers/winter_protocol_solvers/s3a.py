import json,base64,numpy as np,zlib
d=json.load(open('r3.json'));c=d['cases'][0]
ob={o['name']:o for o in c['observations']};R=ob['receiver.json']['json']
cap=np.frombuffer(base64.b64decode(ob['capture.i16']['base64']),'<i2').astype(float)
base,p=3,19;nb=16+R['payload_bytes']*2*7;nch=nb*31
L=np.array([base+(1 if (k+1)%p==0 else 0) for k in range(nch)]);off=np.concatenate([[0],np.cumsum(L)])
chipidx=np.repeat(np.arange(nch),L);FL=len(chipidx)
codes=np.array(R['chip_candidates']);sync=np.array([1 if ch=='1' else -1 for ch in R['sync']])
res=[]
for ci,C in enumerate(codes):
    chips=np.tile(C,nb)
    tmpl=chips[chipidx[:off[16*31]]]*np.repeat(sync,31)[chipidx[:off[16*31]]]
    for s in range(0,513):
        seg=cap[s:s+len(tmpl)]
        if len(seg)<len(tmpl): continue
        res.append((abs(seg@tmpl),seg@tmpl,ci,s))
res.sort(reverse=True);print(res[:6])
def ham(cw):
    # positions1..7
    s=0
    for i in range(7):
        if cw[i]: s^=(i+1)
    if s: cw[s-1]^=1
    return [cw[2],cw[4],cw[5],cw[6]]
for _,v,ci,s in res[:2]:
    C=codes[ci];chips=np.tile(C,nb);seg=cap[s:s+FL]
    soft=np.bincount(chipidx,weights=seg*chips[chipidx],minlength=nch)
    bits=np.sign(soft.reshape(nb,31).sum(1))*np.sign(v)
    b=[1 if x>0 else 0 for x in bits]
    print('sync ok',''.join(map(str,b[:16]))==R['sync'])
    pl=b[16:];ncw=len(pl)//7
    cws=[[pl[j*ncw+i] for j in range(7)] for i in range(ncw)]
    data=[];
    for cw in cws: data+=ham(cw)
    by=bytes(int(''.join(map(str,data[i:i+8])),2) for i in range(0,len(data),8))
    print(by, zlib.crc32(by[:32])==int.from_bytes(by[32:],'big'))
