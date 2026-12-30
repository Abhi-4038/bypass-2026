def reassemble(pcap_path):
    from scapy.all import IP, rdpcap
    pieces = defaultdict(dict)
    for pkt in rdpcap(pcap_path):
        ip = pkt[IP]
        pieces[ip.id][ip.frag * 8] = bytes(ip.payload)   # offset is in 8-byte units
    datagrams = []
    for ip_id in sorted(pieces):
        whole = b"".join(pieces[ip_id][off] for off in sorted(pieces[ip_id]))
        datagrams.append(whole[8:])                      # drop the 8-byte UDP header
    return datagrams
After rebuilding, the first four bytes show four types of message:
Type
Count
Purpose
LDC3
1
Control message that explains the format
LDP3
8
Parts of the first secret, the dispatch
LDA3
2,009
Parts of the encrypted archives
FILL
35
Junk, ignored
Step 3: Read the control message
