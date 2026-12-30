def open_set(i, prev_text):
    ct = cts[i-1]
    ks = hashlib.shake_256(b'EC' + struct.pack('>I', i) + prev_text).digest(len(ct))
    return zlib.decompress(bytes(a ^ b for a, b in zip(ct, ks)))
def records(blob):
    assert blob[:4] == b'LNP3'; p = 4; out = []
    while p < len(blob):
        n = struct.unpack('<I', blob[p:p+4])[0]
        out.append(json.loads(blob[p+4:p+4+n])); p += 4 + n
    return out
What one set looks like
