from Crypto.Cipher import AES
from Crypto.Util.number import long_to_bytes
ct  = bytes.fromhex(d["flag_ciphertext"])
key = long_to_bytes(p)[:16]                       # top 16 bytes of p
pt  = AES.new(key, AES.MODE_CTR, nonce=b"").decrypt(ct)
print(pt.decode())
Output:
Half a key — CTF writeup
5 / 6

BYPASS_CTF{c0ppersm1th_sees_th3_h4lf_y0u_h1d}
