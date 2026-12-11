#!/usr/bin/env bash
# Actual command sequence.
cd ~/BSA-FINAL/EXP-00 || exit
{
for i in $(seq 1 12); do
    echo "===== SAMPLE $i ====="
    date -Ins
    sudo docker stats --no-stream \
    --format "{{.Name}},{{.CPUPerc}},{{.MemUsage}}"
    sleep 5
done
} | tee raw/03_container_resources.txt
