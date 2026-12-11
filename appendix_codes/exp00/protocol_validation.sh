#!/usr/bin/env bash
# Reconstructed capture and count commands from experiment evidence.
cd ~/BSA-FINAL/EXP-00 || exit
mkdir -p raw pcap
sudo timeout -s INT 60 tcpdump -i ens4 -nn -s 0 \
  -w pcap/06_monitoring_validation.pcap \
  'host 192.168.100.1 and (udp port 161 or tcp port 57500)'
{
echo "===== SNMP REQUEST ====="
sudo tcpdump -nn -r pcap/06_monitoring_validation.pcap \
  'udp dst port 161' 2>/dev/null | wc -l
echo "===== SNMP RESPONSE ====="
sudo tcpdump -nn -r pcap/06_monitoring_validation.pcap \
  'udp src port 161' 2>/dev/null | wc -l
echo "===== MDT TCP PACKETS ====="
sudo tcpdump -nn -r pcap/06_monitoring_validation.pcap \
  'tcp port 57500' 2>/dev/null | wc -l
echo "===== MDT CONNECTION ====="
sudo ss -tnp | grep 57500
} | tee raw/07_protocol_validation.txt
