from urllib.parse import urlparse, parse_qs
uri = "upi://pay?pa=singh.make.me.richh@fam"
upi_id = parse_qs(urlparse(uri).query)["pa"][0]
# Split at the first dot to separate surname from the rest
surname, rest = upi_id.split(".", 1)
print("Full UPI ID :", upi_id)     # singh.make.me.richh@fam
print("Surname     :", surname)     # singh
print("Remainder   :", rest)        # make.me.richh@fam
print("Flag        :", "BYPASS_CTF{" + rest + "}")
Output:
Full UPI ID : singh.make.me.richh@fam
Surname     : singh
Remainder   : make.me.richh@fam
Flag        : BYPASS_CTF{make.me.richh@fam}
8 / 10

Final flag
BYPASS_CTF{make.me.richh@fam}
If this exact flag is not accepted, try the variant that keeps the leading dot:
BYPASS_CTF{.make.me.richh@fam} — depending on whether the challenge author
