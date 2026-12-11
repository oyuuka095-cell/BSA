#!/usr/bin/env bash
# Actual collector diagnostics; no configuration change.
cd ~/BSA-FINAL/EXP-00 || exit
{
echo "===== SYSTEM TIME ====="
date -Ins
timedatectl
echo "===== CHRONY TRACKING ====="
chronyc tracking
echo "===== NTP SOURCES ====="
chronyc sources -v
} 2>&1 | tee raw/05_time_sync.txt
