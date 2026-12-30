def open_page(n, prev_answer):
    page = notebook['pages'][n - 1]
    body = base64.b64decode(page['body'])
    key = hashlib.sha256(prev_answer.encode() + salt).digest()
    stream = b''.join(hmac.new(key, n.to_bytes(2, 'big') + c.to_bytes(4, 'big'),
                               hashlib.sha256).digest()
                      for c in range(len(body) // 32 + 1))
    plain = zlib.decompress(bytes(a ^ b for a, b in zip(body, stream)))
    assert hashlib.sha256(plain).hexdigest() == page['sha256']
    return plain
