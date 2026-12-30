import json,hashlib,zlib,base64
L=open('Winter_Protocol.txt').read().split('\n')
H=json.loads(L[0])
C={int(l.split('|',1)[0]):base64.b85decode(l.split('|',1)[1]) for l in L[1:] if l.strip()}
def dec(seq,prev):
    c=C[seq]; k=hashlib.shake_256(b'WP'+seq.to_bytes(4,'big')+prev.encode()).digest(len(c))
    return zlib.decompress(bytes(a^b for a,b in zip(c,k)))
def dispatch():
    # dp[(node)][cost]=(−reward,path)
    dp={(0,0):(0,())}
    for lay in H['layers']:
        n={}
        for (u,c),(r,p) in dp.items():
            for a,b,co,re in lay:
                if a==u and c+co<=H['budget']:
                    k=(b,c+co);v=(r-re,p+(b,))
                    if k not in n or v<n[k]: n[k]=v
        dp=n
    return min(dp.values())
