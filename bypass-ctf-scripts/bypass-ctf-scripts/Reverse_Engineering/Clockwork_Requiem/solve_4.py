def split_records(raw):
    out, pos = [], 0
    while pos < len(raw):
        size = struct.unpack('>I', raw[pos:pos+4])[0]
        out.append(raw[pos+4:pos+4+size])
        pos += 4 + size
    return out
def open_record(blob, number, previous):
    seed = b'CR' + struct.pack('>I', number) + previous.encode()
    stream = hashlib.shake_256(seed).digest(len(blob))
    return zlib.decompress(bytes(x ^ y for x, y in zip(blob, stream)))
records = split_records(sec['ARCV'])
plain = open_record(records[0], 1, dispatch)
print(len(records), 'records; record 1 starts with', plain[:4])
61 records; record 1 starts with b'CVM4'
9 / 26

CVM4 is the promised header, so the key is right. A wrong key is just as easy to spot:
