from scapy.all import rdpcap, IP, Raw
pkts = rdpcap('WLF_Courier_Intercept.pcap')
for p in pkts[:20]:
    print(p[IP].src, p[IP].id, p[IP].frag, bytes(p[IP].payload)[:40])
2 / 10
