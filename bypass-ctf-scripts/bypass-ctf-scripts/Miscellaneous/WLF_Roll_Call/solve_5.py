def decrypt_record(n, previous):
    ct = record_ciphertext[n]                       # base64 parts joined in order
    seed = b"WC" + struct.pack(">I", n) + previous.encode()
    stream = hashlib.shake_256(seed).digest(len(ct))
    return zlib.decompress(bytes(a ^ b for a, b in zip(ct, stream)))
