import csv
import statistics as st
from pathlib import Path
from datetime import datetime

ROOT = Path.home() / "BSA/EXP-01"
RAW = ROOT / "raw/baseline"
RESULTS = ROOT / "results"

def read_csv(path):
    header = None
    with path.open() as f:
        for row in csv.reader(f):
            if not row or row[0].startswith("#"):
                continue

            if "_field" in row and "_time" in row:
                header = row
                continue

            if header and len(row) == len(header):
                yield dict(zip(header, row))

def extract(path, field, pool=None):
    data = {}

    for r in read_csv(path):
        if r["_field"] != field:
            continue

        if pool and r.get("name") != pool:
            continue

        t = datetime.fromisoformat(
            r["_time"].replace("Z", "+00:00")
        )

        value = float(r["_value"])

        if t in data and data[t] != value:
            raise ValueError(
                f"Timestamp conflict: {path} {field} {t}"
            )

        data[t] = value

    return dict(sorted(data.items()))

def memory_percent(used, free):
    return {
        t: 100 * used[t] / (used[t] + free[t])
        for t in used.keys() & free.keys()
        if used[t] + free[t] > 0
    }

def summarize(run, method, metric, data):
    times = sorted(data)
    values = [data[t] for t in times]

    if not values:
        print("MISSING:", run, method, metric)
        return None

    intervals = [
        (b-a).total_seconds()
        for a, b in zip(times, times[1:])
    ]

    return {
        "run": run,
        "method": method,
        "metric": metric,
        "samples": len(values),
        "mean": round(st.mean(values), 6),
        "min": round(min(values), 6),
        "max": round(max(values), 6),
        "std": round(
            st.stdev(values) if len(values)>1 else 0, 6
        ),
        "mean_interval_s": round(
            st.mean(intervals) if intervals else 0, 6
        ),
        "max_interval_s": round(
            max(intervals) if intervals else 0, 6
        )
    }

rows = []

for run in range(1, 4):

    snmp = RAW / f"run{run}_snmp_resources.csv"
    cpu = RAW / f"run{run}_mdt_cpu.csv"
    mem = RAW / f"run{run}_mdt_memory.csv"

    mapping = [
        ("CPU_5sec", "cpu_5sec", "five_seconds"),
        ("CPU_1min", "cpu_1min", "one_minute"),
        ("CPU_5min", "cpu_5min", "five_minutes")
    ]

    for metric, sf, mf in mapping:

        rows.append(summarize(
            run, "SNMP", metric,
            extract(snmp, sf)
        ))

        rows.append(summarize(
            run, "MDT", metric,
            extract(cpu, mf)
        ))

    su = extract(snmp, "memory_used")
    sf = extract(snmp, "memory_free")

    mu = extract(mem, "used_memory", "Processor")
    mf = extract(mem, "free_memory", "Processor")

    for method, used, free in [
        ("SNMP", su, sf),
        ("MDT", mu, mf)
    ]:
        rows.append(summarize(
            run, method, "RAM_used_bytes", used
        ))

        rows.append(summarize(
            run, method, "RAM_free_bytes", free
        ))

        rows.append(summarize(
            run, method, "RAM_utilization_pct",
            memory_percent(used, free)
        ))

rows = [r for r in rows if r is not None]

if not rows:
    raise SystemExit("No valid data")

output = RESULTS / "baseline_resource_statistics.csv"

with output.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

lines = []

header = (
    f"{'Run':<5}{'Method':<8}{'Metric':<24}"
    f"{'N':>5}{'Mean':>18}{'Min':>18}"
    f"{'Max':>18}{'Std':>14}{'Interval':>12}"
)

lines.append(header)
lines.append("=" * len(header))

for r in rows:
    lines.append(
        f"{r['run']:<5}{r['method']:<8}"
        f"{r['metric']:<24}{r['samples']:>5}"
        f"{r['mean']:>18.4f}{r['min']:>18.4f}"
        f"{r['max']:>18.4f}{r['std']:>14.4f}"
        f"{r['mean_interval_s']:>12.6f}"
    )

lines.append(f"\nTOTAL SERIES: {len(rows)}")
lines.append("EXPECTED SERIES: 36")
lines.append(f"SAVED: {output}")

report = "\n".join(lines)

(RESULTS / "baseline_resource_statistics.txt").write_text(
    report + "\n"
)

print(report)
