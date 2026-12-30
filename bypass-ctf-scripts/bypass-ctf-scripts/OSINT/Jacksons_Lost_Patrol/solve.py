import struct, sys
d = open(sys.argv[1], 'rb').read()
i = 8                                   # skip the PNG signature
while i < len(d):
    n, = struct.unpack('>I', d[i:i+4])
    print(d[i+4:i+8].decode('latin1'), n)
    i += 12 + n
Chunk
Size (bytes)
Meaning
IHDR
13
Normal header
tEXt
5,118
Text metadata with the keyword Survey
caPT
292,993
Not a standard chunk: the hidden data
IDAT
3,263
The visible pixels
IEND
0
Normal end marker
The Survey text is JSON. It is the full rulebook for the first two steps:
