import json, hashlib, zlib, base64
lines = open('Winter_Protocol.txt').read().split('\n')
HEADER = json.loads(lines[0])
CT = {int(l.split('|', 1)[0]): base64.b85decode(l.split('|', 1)[1])
      for l in lines[1:] if l.strip()}
def dec(seq: int, prev: str) -> bytes:
    c = CT[seq]
    seed = b'WP' + seq.to_bytes(4, 'big') + prev.encode()
    ks = hashlib.shake_256(seed).digest(len(c))
    return zlib.decompress(bytes(a ^ b for a, b in zip(c, ks)))
