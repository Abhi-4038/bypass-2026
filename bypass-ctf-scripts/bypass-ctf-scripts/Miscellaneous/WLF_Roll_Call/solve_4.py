import base64, hmac, zlib
def open_archive(token):
    meta = json.loads(next(r[2] for r in rows if r[0] == "archive"))
    parts = sorted((r for r in rows if r[0] == "archive_data"), key=lambda r: int(r[1]))
    ct = base64.b64decode("".join(r[2] for r in parts))
    key = hashlib.sha256(token.encode()).digest()
    nonce = bytes.fromhex(meta["nonce"])
    stream = b"".join(hmac.new(key, nonce + struct.pack(">I", i), hashlib.sha256).digest()
                      for i in range(len(ct) // 32 + 1))
    inner = zlib.decompress(bytes(a ^ b for a, b in zip(ct, stream)))
    assert len(inner) == meta["bytes"]
    assert hashlib.sha256(inner).hexdigest() == meta["sha256"]
    return inner
Both checks pass. The output is 315,421 bytes with SHA-256
1b62c5723efbe7348f21d23a2250474c903d23918d25b2bb03fe9fca263f24bf , exactly as the
