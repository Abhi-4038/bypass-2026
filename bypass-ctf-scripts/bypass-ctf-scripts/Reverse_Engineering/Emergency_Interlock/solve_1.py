def open_note(n, body_b64, previous_answer, salt):
    key = sha256(previous_answer.encode() + salt).digest()
    body = b64decode(body_b64)
    stream, counter = b'', 0
    while len(stream) < len(body):
        msg = n.to_bytes(2, 'big') + counter.to_bytes(4, 'big')
        stream += hmac.new(key, msg, sha256).digest()
        counter += 1
    return zlib.decompress(bytes(a ^ b for a, b in zip(body, stream)))
