from positions 2, 4, 5, 6 (zero-indexed) to get one nibble per codeword.
6. Validate: Pair nibbles into 36 bytes. The last 4 bytes are a big-endian CRC-32 of the
first 32 bytes. Only the genuine frame (not the interfering one) passes this check.
Answer: The 32-character ASCII message.
5 / 18
