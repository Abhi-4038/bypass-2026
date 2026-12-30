import collections, hashlib, itertools, struct, zlib
data = open('Clockwork_Requiem.cvm', 'rb').read()
sec, pos = {}, 4                                  # skip the 4-byte magic "CVM3"
while pos < len(data):
    tag = data[pos:pos+4].decode()
    size = struct.unpack('>I', data[pos+4:pos+8])[0]
    sec[tag] = data[pos+8:pos+8+size]
    pos += 8 + size
    print(tag, size)
