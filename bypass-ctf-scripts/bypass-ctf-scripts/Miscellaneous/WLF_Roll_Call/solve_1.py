import csv, json, hashlib, struct
csv.field_size_limit(10**9)
rows = list(csv.reader(open("WLF_Roll_Call.csv")))[1:]
sealed = {int(r[1]): json.loads(r[2]) for r in rows if r[0] == "sealed"}
def decrypt_page(n, previous_answer):
    page = sealed[n]
    nonce = bytes.fromhex(page["nonce"])
    ct = bytes.fromhex(page["ciphertext"])
    canonical = json.dumps(previous_answer, separators=(",", ":"), ensure_ascii=True)
    key = hashlib.sha256(canonical.encode()).digest()
    stream = b"".join(
        hashlib.blake2b(nonce + struct.pack(">I", i), key=key, digest_size=32).digest()
        for i in range(len(ct) // 32 + 1))
    pt = bytes(a ^ b for a, b in zip(ct, stream))
    return pt.decode() if hashlib.sha256(pt).hexdigest() == page["digest"] else None
Worked example: page 1 to page 2
