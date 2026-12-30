def open_note(notebook, n, previous_answer):
    page = notebook["pages"][n - 1]
    key = hashlib.sha256(previous_answer.encode() +
bytes.fromhex(notebook["salt"])).digest()
    body, stream, ctr = base64.b64decode(page["body"]), b"", 0
    while len(stream) < len(body):
        stream += hmac.new(key, struct.pack(">HI", n, ctr),
hashlib.sha256).digest()
        ctr += 1
    text = zlib.decompress(bytes(a ^ b for a, b in zip(body, stream)))
    assert hashlib.sha256(text).hexdigest() == page["sha256"]
    return text
