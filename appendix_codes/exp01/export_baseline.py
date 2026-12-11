import csv
import subprocess
from pathlib import Path

root = Path.home() / "BSA/EXP-01"
out = root / "raw/baseline"
out.mkdir(parents=True, exist_ok=True)

measurements = {
    "snmp_interfaces":
        "snmp_interfaces",

    "mdt_interfaces":
        "Cisco-IOS-XE-interfaces-oper:interfaces/interface",

    "snmp_resources":
        "snmp_resources",

    "mdt_cpu":
        "Cisco-IOS-XE-process-cpu-oper:cpu-usage/cpu-utilization",

    "mdt_memory":
        "Cisco-IOS-XE-memory-oper:memory-statistics/memory-statistic"
}

with open(root / "logs/baseline_windows.csv") as f:
    windows = list(csv.DictReader(f))

for window in windows:

    run = window["run"]
    start = window["start_utc"]
    stop = window["stop_utc"]

    print(f"\n===== RUN {run} =====")

    for label, measurement in measurements.items():

        query = f'''
from(bucket: "network-metrics")
    |> range(
        start: time(v: "{start}"),
        stop: time(v: "{stop}")
    )
    |> filter(fn: (r) =>
        r._measurement == "{measurement}")
'''

        path = out / f"run{run}_{label}.csv"

        with open(path, "w") as output:
            subprocess.run(
                [
                    "sudo", "docker", "exec",
                    "influxdb2", "influx", "query",
                    "--org", "BSA-Telemetry",
                    "--raw", query
                ],
                stdout=output,
                check=True
            )

        print(
            f"{path.name}: "
            f"{path.stat().st_size:,} bytes"
        )

print("\nALL EXPORTS COMPLETED")
