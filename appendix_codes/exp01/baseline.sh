#!/bin/bash

set -euo pipefail

cd "$HOME/BSA/EXP-01"

echo "run,start_utc,stop_utc" > logs/baseline_windows.csv

for run in 1 2 3
do
    echo "================================"
    echo "BASELINE RUN $run"
    echo "================================"

    start=$(date -u +%Y-%m-%dT%H:%M:%S.%NZ)

    vmstat 1 301 > "logs/vmstat_run${run}.txt" &
    vm_pid=$!

    for ((i=1; i<=300; i++))
    do
        sleep 1

        if (( i % 30 == 0 ))
        then
            echo "RUN $run: $i / 300 seconds"
        fi
    done

    stop=$(date -u +%Y-%m-%dT%H:%M:%S.%NZ)

    wait "$vm_pid"

    echo "$run,$start,$stop" \
        >> logs/baseline_windows.csv

    echo "RUN $run COMPLETED"

    if [ "$run" -lt 3 ]
    then
        echo "REST: 30 seconds"
        sleep 30
    fi
done

echo "================================"
echo "ALL BASELINE RUNS COMPLETED"
echo "================================"

cat logs/baseline_windows.csv
