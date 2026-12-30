from scapy.all import rdpcap, IP
from collections import defaultdict
packets = rdpcap('WLF_Midnight_Dispatch.pcap')
fragments = defaultdict(list)
for packet in packets:
if IP not in packet:
continue
ip = packet[IP]
payload = bytes(ip)[ip.ihl * 4:ip.len]
fragments[(ip.src, ip.id)].append(
(ip.frag * 8, int(ip.flags) & 1, payload)
)
