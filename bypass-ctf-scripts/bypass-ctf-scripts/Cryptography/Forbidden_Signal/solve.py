import json
from binascii import unhexlify
# ---- GF(2^128) arithmetic, exactly as AES-GCM defines it ----
R = 0xe1000000000000000000000000000000
def gf_mul(x, y):
    z, v = 0, x
    for i in range(128):
        if (y >> (127 - i)) & 1:
            z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z
def gf_pow(x, e):
    r, b = 1 << 127, x          # 1<<127 is the field's identity element "1"
    while e:
        if e & 1:
            r = gf_mul(r, b)
        b = gf_mul(b, b); e >>= 1
    return r
gf_inv  = lambda x: gf_pow(x, (1 << 128) - 2)   # Fermat inverse
gf_sqrt = lambda x: gf_pow(x, 1 << 127)         # unique square root
b2i = lambda b: int.from_bytes(b, "big")
i2b = lambda x: x.to_bytes(16, "big")
def ghash(H, aad, ct):
    blk = lambda d: [b2i((d[i:i+16] + b"\x00"*16)[:16]) for i in range(0, len(d), 16)]
    data = blk(aad) + blk(ct) + [(len(aad)*8 << 64) | (len(ct)*8)]  # length block
    y = 0
    for x in data:
        y = gf_mul(y ^ x, H)
    return y
# ---- load the handout ----
d = json.load(open("transmissions.json"))
hx = lambda k: unhexlify(d[k])
ct1, tag1 = hx("ct1"), hx("tag1")
ct2, tag2 = hx("ct2"), hx("tag2")
taad, tct = hx("target_aad"), hx("target_ct")
# ---- step 1: recover the hash subkey H ----
# both logs are one block, empty AAD, so:  T1 ^ T2 = (C1 ^ C2) * H^2
H2 = gf_mul(b2i(tag1) ^ b2i(tag2), gf_inv(b2i(ct1) ^ b2i(ct2)))
H  = gf_sqrt(H2)
6 / 7

# ---- step 2: recover the per-nonce mask S ----
S = b2i(tag1) ^ ghash(H, b"", ct1)
# ---- step 3: sanity check - both known tags must reproduce ----
assert i2b(ghash(H, b"", ct1) ^ S) == tag1
assert i2b(ghash(H, b"", ct2) ^ S) == tag2
# ---- step 4: forge the tag for the target transmission ----
forged = i2b(ghash(H, taad, tct) ^ S)
print("H    =", i2b(H).hex())
print("flag = BYPASS_CTF{%s}" % forged.hex())
11. Flag and takeaways
BYPASS_CTF{053407e2800721e405e47803e978b8a6}
What to remember:
