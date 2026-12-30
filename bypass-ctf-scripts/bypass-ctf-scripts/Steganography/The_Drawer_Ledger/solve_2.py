def unseal(material, sealed):
    """HMAC-SHA256 counter-mode stream, checked against the given SHA256."""
    key = hashlib.sha256(material).digest()
    ct = bytes.fromhex(sealed["ciphertext"])
    stream = b"".join(hmac.new(key, struct.pack(">I", i), "sha256").digest()
                      for i in range(len(ct) // 32 + 1))
    pt = bytes(a ^ b for a, b in zip(ct, stream))
    assert hashlib.sha256(pt).hexdigest() == sealed["sha256"], "wrong key"
    return pt
