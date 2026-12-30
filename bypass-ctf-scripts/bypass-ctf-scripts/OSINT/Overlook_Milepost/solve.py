import struct, sys
data, p = open(sys.argv[1], "rb").read(), 8      # skip the 8-byte signature
while p < len(data):
    n, = struct.unpack(">I", data[p:p+4])
    print(data[p+4:p+8].decode(), n)
    p += 12 + n                                   # length + type + body + CRC
Chunk
Bytes
Meaning
IHDR
13
Image header
tEXt
168,789
Keyword Survey , then JSON
IDAT
2,648
The visible pixels
IEND
0
End of file
There is no data after IEND. Pillow reads the text chunk directly:
import json
from PIL import Image
survey = json.loads(Image.open("Overlook_Milepost.png").info["Survey"])
The JSON states its own rules. These are the fields that matter:
Field
Content
layout , chart_width
