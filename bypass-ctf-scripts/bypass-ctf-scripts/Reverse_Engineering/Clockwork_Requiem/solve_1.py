def decode(raw):
    """scrambled bytes -> list of (opcode, a, b)"""
    return [(raw[i+1] ^ 0x9E, raw[i] ^ 0x75, raw[i+2] ^ 0x03)
            for i in range(0, len(raw), 3)]
