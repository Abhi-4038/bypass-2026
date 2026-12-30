def open_page(page, previous_answer, salt):
    key = hashlib.sha256(previous_answer.encode() + salt).digest()
    body = base64.b64decode(page["body"])
    stream, counter = b"", 0
    while len(stream) < len(body):
        msg = page["number"].to_bytes(2, "big") + counter.to_bytes(4, "big")
        stream += hmac.new(key, msg, hashlib.sha256).digest()
        counter += 1
    try:
        plain = zlib.decompress(bytes(a ^ b for a, b in zip(body, stream)))
    except zlib.error:
        return None                       # wrong key: not a zlib stream
    return plain if hashlib.sha256(plain).hexdigest() == page["sha256"] else None
