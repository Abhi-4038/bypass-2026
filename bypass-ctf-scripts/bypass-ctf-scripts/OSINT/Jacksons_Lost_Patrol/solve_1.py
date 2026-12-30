def open_record(k, previous):                # previous: bytes
    c = records[k - 1]
    stream = hashlib.shake_256(b'BT' + c[:4] + previous).digest(len(c) - 4)
    return zlib.decompress(bytes(a ^ b for a, b in zip(c[4:], stream)))
page1 = open_record(1, dispatch)
page2 = open_record(2, '\n'.join([answer_1a, answer_1b]).encode())
This design has two useful effects:
