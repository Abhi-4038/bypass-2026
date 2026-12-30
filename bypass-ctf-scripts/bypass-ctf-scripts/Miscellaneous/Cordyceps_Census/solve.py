def dec(seq, prev):
    blob = assemble(seq)
    key = shake_256(b'CC' + seq.to_bytes(4,'big') + prev.encode()).digest(len(blob))
    return zlib.decompress(xor(blob, key))
What counts as “previous answers”
