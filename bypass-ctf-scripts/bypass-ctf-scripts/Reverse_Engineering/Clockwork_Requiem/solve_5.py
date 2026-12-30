import json, random
import numpy as np
def split_puzzles(plain):
    """CVM4, then SPEC (text) and DATA (JSON) sections in pairs"""
    pos, spec = 4, None
    while pos < len(plain):
        tag, size = plain[pos:pos+4], struct.unpack('>I', plain[pos+4:pos+8])[0]
        body = plain[pos+8:pos+8+size]
        pos += 8 + size
        if tag == b'SPEC': spec = body.decode()
        else: yield spec, json.loads(body)
puzzles = list(split_puzzles(plain))
for spec, files in puzzles:
    print(spec.split('\n')[0], '|', [f['name'] for f in files])
Interaction Ghost | ['samples.json']
Exponent Ledger | ['observations.json']
Three habits of the author shape the whole chain:
