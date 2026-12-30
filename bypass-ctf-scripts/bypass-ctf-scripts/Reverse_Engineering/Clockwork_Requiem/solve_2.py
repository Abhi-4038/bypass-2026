def rol(x, n):
    n %= 8
    return ((x << n) | (x >> (8 - n))) & 255
def forward(m, op, a, b):
    if   op == 'XOR':    m[a] ^= b
    elif op == 'ADD':    m[a] = (m[a] + b) & 255
    elif op == 'ROL':    m[a] = rol(m[a], b)
    elif op == 'SWAP':   m[a], m[b] = m[b], m[a]
    elif op == 'MIX':    m[a] = (m[a] + m[b]) & 255
    elif op == 'MUL':    m[a] = m[a] * (2*b + 1) & 255
    elif op == 'XORMIX': m[a] ^= m[b]
def score(names):
