import csv
import statistics as st
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from decimal import Decimal

ROOT = Path.home() / "BSA/EXP-01"
RAW = ROOT / "raw/baseline"
RESULTS = ROOT / "results"

RESULTS.mkdir(exist_ok=True)

def timestamp(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    ).timestamp()

def read_flux(path):
    header = None

    with path.open() as f:
        for row in csv.reader(f):
            if not row or row[0].startswith("#"):
                continue

            if "_time" in row and "_field" in row:
                header = row
                continue

            if header and len(row) == len(header):
                yield dict(zip(header, row))

def percentile(values, p):
    if not values:
        return None

    values = sorted(values)
    pos = (len(values) - 1) * p / 100
    lo = int(pos)
    hi = min(lo + 1, len(values) - 1)

    return values[lo] + (
        values[hi] - values[lo]
    ) * (pos - lo)

def rounded(value):
    return round(value, 6) if value is not None else ""

FIELDS = {
    "snmp_interfaces": {
        "ifHCInOctets": "RX_bytes",
        "ifHCOutOctets": "TX_bytes"
    },
    "mdt_interfaces": {
        "statistics/in_octets": "RX_bytes",
        "statistics/out_octets_64": "TX_bytes"
    }
}

with open(ROOT / "logs/baseline_windows.csv") as f:
    windows = list(csv.DictReader(f))

results = []

for window in windows:
    run = window["run"]

    duration = (
        timestamp(window["stop_utc"])
        - timestamp(window["start_utc"])
    )

    for dataset, mapping in FIELDS.items():

        protocol = (
            "SNMP" if dataset.startswith("snmp")
            else "MDT"
        )

        path = RAW / f"run{run}_{dataset}.csv"
        series = defaultdict(list)

        for row in read_flux(path):

            field = row.get("_field")

            if field not in mapping:
                continue

            interface = (
                row.get("ifName")
                or row.get("name")
                or ""
            )

            interface = interface.replace(
                "GigabitEthernet", "Gi"
            )

            if interface not in ("Gi2", "Gi3", "Gi4"):
                continue

            try:
                t = timestamp(row["_time"])
                v = Decimal(row["_value"])
            except (ValueError, ArithmeticError):
                continue

            series[(interface, field)].append((t, v))

        for (interface, field), points in sorted(
            series.items()
        ):

            points.sort()

            raw_count = len(points)

            unique = {}
            conflicts = 0

            for t, v in points:
                if t in unique and unique[t] != v:
                    conflicts += 1
                unique[t] = v

            points = sorted(unique.items())
            n = len(points)

            intervals = [
                points[i][0] - points[i-1][0]
                for i in range(1, n)
            ]

            deltas = [
                points[i][1] - points[i-1][1]
                for i in range(1, n)
            ]

            unchanged = sum(d == 0 for d in deltas)
            negative = sum(d < 0 for d in deltas)

            elapsed = (
                points[-1][0] - points[0][0]
                if n > 1 else 0
            )

            rate = None

            if elapsed > 0 and negative == 0 and conflicts == 0:
                rate = float(
                    points[-1][1] - points[0][1]
                ) * 8 / elapsed

            result = {
                "run": run,
                "protocol": protocol,
                "interface": interface,
                "metric": mapping[field],
                "field": field,
                "duration_s": rounded(duration),
                "expected_nominal": rounded(duration),
                "raw_samples": raw_count,
                "unique_samples": n,
                "duplicate_timestamps": raw_count - n,
                "timestamp_conflicts": conflicts,
                "completeness_pct": rounded(
                    n / duration * 100
                ),
                "mean_interval_s": rounded(
                    st.mean(intervals) if intervals else None
                ),
                "min_interval_s": rounded(
                    min(intervals) if intervals else None
                ),
                "max_interval_s": rounded(
                    max(intervals) if intervals else None
                ),
                "std_interval_s": rounded(
                    st.stdev(intervals)
                    if len(intervals) > 1 else None
                ),
                "p95_interval_s": rounded(
                    percentile(intervals, 95)
                ),
                "p99_interval_s": rounded(
                    percentile(intervals, 99)
                ),
                "unchanged_pct": rounded(
                    unchanged / len(deltas) * 100
                    if deltas else None
                ),
                "negative_deltas": negative,
                "baseline_bps": rounded(rate)
            }

            results.append(result)

if not results:
    raise SystemExit("ERROR: NO DATA FOUND")

output = RESULTS / "baseline_interface_statistics.csv"

with output.open("w", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=list(results[0])
    )
    writer.writeheader()
    writer.writerows(results)

print("=" * 105)
print("EXP-01 BASELINE INTERFACE STATISTICS")
print("=" * 105)

print(
    f"{'Run':<5}{'Method':<8}{'IF':<6}"
    f"{'Metric':<12}{'Samples':>9}"
    f"{'Comp.%':>11}{'Mean(s)':>11}"
    f"{'Std(s)':>11}{'Same%':>11}"
    f"{'Rate(bps)':>14}"
)

for r in results:
    print(
        f"{r['run']:<5}"
        f"{r['protocol']:<8}"
        f"{r['interface']:<6}"
        f"{r['metric']:<12}"
        f"{r['unique_samples']:>9}"
        f"{r['completeness_pct']:>11}"
        f"{r['mean_interval_s']:>11}"
        f"{r['std_interval_s']:>11}"
        f"{r['unchanged_pct']:>11}"
        f"{r['baseline_bps']:>14}"
    )

print("=" * 105)
print("TOTAL SERIES:", len(results))
print("EXPECTED SERIES: 36")
print("SAVED:", output)
