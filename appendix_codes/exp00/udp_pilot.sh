#!/usr/bin/env bash
# Client1; actual command sequence from pasted log.
cd ~/BSA-FINAL/EXP-00 || exit
mkdir -p raw
for rate in 1 2 3 4 5 6 8 10 20 30 40; do
    echo "===== UDP ${rate} Mbps ====="
    date -Ins
    iperf3 -c 10.20.20.10 \
        -u -b "${rate}M" -l 1200 -t 30 -i 1 \
        --get-server-output | tee "raw/udp_${rate}Mbps.txt"
    sleep 10
done
