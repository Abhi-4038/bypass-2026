from 8 of the remaining shards and check the rest; one pair per group makes every
column consistent. Those two are the corrupt shards.
3. The coefficients (constant first) form 8 rows × 20 bytes. Parse the frame (index, length,
text, CRC32) and order the chunks.
Record 34
