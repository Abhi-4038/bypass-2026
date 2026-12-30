def open_archive(k, parts, previous):
    ciphertext = b"".join(p[0] for p in parts)
    seed = b"LL" + struct.pack(">I", k) + previous
    keystream = hashlib.shake_256(seed).digest(len(ciphertext))
    return zlib.decompress(bytes(a ^ b for a, b in zip(ciphertext, keystream)))
The first 8 bytes of archive 1 show that the method works:
Data
Bytes
Encrypted
fa 33 83 98 8e 9d f6 06
Key stream
82 e9 fe ce 5f 13 12 b0
XOR result
78 da 7d 56 d1 8e e4 b6
The result begins with 78 da , the usual start of zlib data. It decompressed to 3,777 bytes
