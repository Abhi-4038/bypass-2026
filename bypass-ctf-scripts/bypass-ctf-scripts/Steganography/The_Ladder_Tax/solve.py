import struct
data = open('The_Ladder_Tax.png', 'rb').read()
pos = 8                               # skip the 8-byte PNG signature
while pos < len(data):
    size, = struct.unpack('>I', data[pos:pos + 4])
    print(data[pos + 4:pos + 8].decode(), size)
    pos += size + 12                  # length + type + body + checksum
2 / 23

IHDR 13
acTL 8
fcTL 26
IDAT 2032192
fcTL 26
fdAT 255208
fcTL 26
fdAT 259199
... (261 chunks in total)
The acTL , fcTL and fdAT chunks only exist in an APNG (animated PNG). Many image
