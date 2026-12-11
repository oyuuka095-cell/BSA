import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path.home() / "BSA/EXP-01"
OUT = ROOT / "results"

with (OUT / "baseline_packet_statistics.csv").open() as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(dict)

for r in rows:
    key = (
        r["run"],
        r["interface"],
        r["metric"]
    )
    groups[key][r["method"]] = r

results = []

for key, pair in sorted(groups.items()):

    if "SNMP" not in pair or "MDT" not in pair:
        print("MISSING PAIR:", key)
        continue

    s = pair["SNMP"]
    m = pair["MDT"]

    sd = int(s["delta"])
    md = int(m["delta"])

    if not s["rate_per_s"] or not m["rate_per_s"]:
        print("INVALID RATE:", key)
        continue

    sr = float(s["rate_per_s"])
    mr = float(m["rate_per_s"])

    abs_diff = abs(sd - md)
    rate_diff = abs(sr - mr)

    denominator = (abs(sr) + abs(mr)) / 2

    relative_diff = (
        rate_diff / denominator * 100
        if denominator > 0 else 0
    )

    results.append({
        "run": key[0],
        "interface": key[1],
        "metric": key[2],
        "snmp_delta": sd,
        "mdt_delta": md,
        "absolute_delta_difference": abs_diff,
        "snmp_rate": sr,
        "mdt_rate": mr,
        "absolute_rate_difference": rate_diff,
        "symmetric_rate_difference_pct":
            round(relative_diff, 6)
    })

output = OUT / "baseline_counter_comparison.csv"

with output.open("w", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

print("=" * 90)
print("EXP-01 COUNTER COMPARISON")
print("=" * 90)

for r in results:
    print(
        r["run"],
        r["interface"],
        r["metric"],
        "SNMP =", r["snmp_delta"],
        "MDT =", r["mdt_delta"],
        "Diff =", r["absolute_delta_difference"],
        "RateDiff% =",
        r["symmetric_rate_difference_pct"]
    )

print("\n===== SUMMARY =====")

print("TOTAL PAIRS:", len(results))
print("EXPECTED PAIRS:", 90)

print(
    "EXACT DELTA MATCH:",
    sum(
        r["absolute_delta_difference"] == 0
        for r in results
    )
)

print(
    "BOTH ZERO:",
    sum(
        r["snmp_delta"] == 0
        and r["mdt_delta"] == 0
        for r in results
    )
)

print(
    "MAXIMUM DELTA DIFFERENCE:",
    max(
        r["absolute_delta_difference"]
        for r in results
    )
)

print("\n===== ACTIVE COUNTER PAIRS =====")

active = [
    r for r in results
    if r["snmp_delta"] != 0
    or r["mdt_delta"] != 0
]

print("ACTIVE PAIRS:", len(active))

for r in active:
    print(
        r["run"],
        r["interface"],
        r["metric"],
        "SNMP =", r["snmp_delta"],
        "MDT =", r["mdt_delta"],
        "RateDiff% =",
        r["symmetric_rate_difference_pct"]
    )

if active:
    mean_diff = sum(
        r["symmetric_rate_difference_pct"]
        for r in active
    ) / len(active)

    print(
        "MEAN ACTIVE RATE DIFFERENCE (%):",
        round(mean_diff, 6)
    )

print("SAVED:", output)
