#!/usr/bin/env bash
# Reconstructed equivalent of the refined run; run only with lab server ready.
cd ~/BSA-FINAL/EXP-00 || exit
mkdir -p raw/udp_refined
for rate in 3 4 5 6 7 8 10; do
  for run in 1 2 3; do
    iperf3 -c 10.20.20.10 -u -b "${rate}M" -l 1200 -t 30 -i 1 -J \
      > "raw/udp_refined/udp_${rate}M_run${run}.json"
    sleep 10
  done
done
