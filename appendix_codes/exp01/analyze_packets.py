import csv
from pathlib import Path
from collections import defaultdict
from datetime import datetime

ROOT = Path.home() / "BSA/EXP-01"
RAW = ROOT / "raw/baseline"
OUT = ROOT / "results"

mapping = {
    "ifHCInUcastPkts": "statistics/in_unicast_pkts",
    "ifHCOutUcastPkts": "statistics/out_unicast_pkts",
    "ifHCInMulticastPkts": "statistics/in_multicast_pkts",
    "ifHCOutMulticastPkts": "statistics/out_multicast_pkts",
    "ifHCInBroadcastPkts": "statistics/in_broadcast_pkts",
    "ifHCOutBroadcastPkts": "statistics/out_broadcast_pkts",
    "ifInErrors": "statistics/in_errors",
    "ifOutErrors": "statistics/out_errors",
    "ifInDiscards": "statistics/in_discards",
    "ifOutDiscards": "statistics/out_discards"
}

interfaces = ["Gi2", "Gi3", "Gi4"]

def read_data(path, method):
    data = defaultdict(dict)
    header = None

    with path.open() as f:
        for row in csv.reader(f):

            if not row or row[0].startswith("#"):
                continue

            if "_field" in row and "_time" in row:
                header = row
                continue

            if not header or len(row) != len(header):
                continue

            r = dict(zip(header, row))

            if method == "SNMP":
                iface = r.get("ifName", "")
                field = r["_field"]

                if field not in mapping:
                    continue
            else:
                iface = r.get("name", "").replace(
                    "GigabitEthernet", "Gi"
                )

                reverse = {
                    v: k for k, v in mapping.items()
                }

                field = reverse.get(r["_field"])

                if not field:
                    continue

            if iface not in interfaces:
                continue

            try:
                value = int(r["_value"])
                time = datetime.fromisoformat(
                    r["_time"].replace("Z", "+00:00")
                )
            except ValueError:
                continue

            series = data[(iface, field)]

            if time in series and series[time] != value:
                raise ValueError(
                    f"Timestamp conflict: {iface} {field}"
                )

            series[time] = value

    return data

results = []

for run in range(1, 4):
    for method, suffix in [
        ("SNMP", "snmp_interfaces"),
        ("MDT", "mdt_interfaces")
    ]:
        path = RAW / f"run{run}_{suffix}.csv"
        data = read_data(path, method)

        for iface in interfaces:
            for field in mapping:

                series = data.get((iface, field), {})

                if len(series) < 2:
                    print("MISSING:", run, method, iface, field)
                    continue

                times = sorted(series)
                values = [series[t] for t in times]

                duration = (
                    times[-1] - times[0]
                ).total_seconds()

                deltas = [
                    b-a for a, b in zip(values, values[1:])
                ]

                negative = sum(d < 0 for d in deltas)

                delta = values[-1] - values[0]

                rate = (
                    delta / duration
                    if duration > 0 and negative == 0
                    else None
                )

                results.append({
                    "run": run,
                    "method": method,
                    "interface": iface,
                    "metric": field,
                    "samples": len(values),
                    "first": values[0],
                    "last": values[-1],
                    "delta": delta,
                    "duration_s": round(duration, 6),
                    "rate_per_s": (
                        round(rate, 6)
                        if rate is not None else ""
                    ),
                    "negative_deltas": negative
                })

if not results:
    raise SystemExit("NO VALID DATA")

output = OUT / "baseline_packet_statistics.csv"

with output.open("w", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

print("=" * 90)
print("EXP-01 PACKET COUNTER STATISTICS")
print("=" * 90)

for r in results:
    print(
        r["run"],
        r["method"],
        r["interface"],
        r["metric"],
        "N =", r["samples"],
        "Delta =", r["delta"],
        "Rate =", r["rate_per_s"]
    )

print("\nTOTAL SERIES:", len(results))
print("EXPECTED SERIES:", 180)

print(
    "NEGATIVE DELTAS:",
    sum(r["negative_deltas"] for r in results)
)

print("SAVED:", output)
