import hashlib
from Crypto.Cipher import AES
key = hashlib.sha256(x.to_bytes((x.bit_length() + 7) // 8, "big")).digest()[:16]
pt = AES.new(key, AES.MODE_CTR, nonce=b"").decrypt(ct)
print(pt.decode())
Output:
BYPASS_CTF{sm00th_ord3rs_sp1ll_th3_wh0le_s3cr3t}
