"""Reconstructed analysis, supports actual older iperf3 JSON layout.
Run from ~/BSA-FINAL/EXP-00 on Client1. Never treat estimated RX as measured."""
import csv, json, re, statistics as st
from pathlib import Path
files = sorted(Path("raw/udp_refined").glob("*.json"))
rows = []
for p in files:
    try:
        d = json.loads(p.read_text())
        if d.get("error"):
            raise ValueError(d["error"])
        m = re.fullmatch(r"udp_(\d+)M_run(\d+)", p.stem)
        if m is None:
            raise ValueError("unexpected filename")
        r = d["end"]["sum"]
        required = ("bits_per_second", "lost_percent", "jitter_ms",
                    "packets", "lost_packets")
        if r.get("sender") is not True or not all(k in r for k in required):
            raise ValueError("unverified schema")
        tx = float(r["bits_per_second"]) / 1e6
        loss = float(r["lost_percent"])
        if not 0 <= loss <= 100:
            raise ValueError("invalid loss")
        rows.append((int(m[1]), int(m[2]), tx,
                     tx * (1-loss/100), loss, float(r["jitter_ms"])))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(p.name, "UNVERIFIED:", exc)
rows.sort()
fields = ["rate_mbps", "run", "tx_mbps", "estimated_rx_mbps",
          "loss_percent", "jitter_ms"]
out = Path("results")
out.mkdir(exist_ok=True)
with (out/"udp_refined.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(fields)
    w.writerows(rows)
for rate in sorted({r[0] for r in rows}):
    group = [r[2:] for r in rows if r[0] == rate]
    print("LOAD:", rate, "Mbps; Runs:", len(group))
    for key, v in zip(fields[2:], zip(*group)):
        print(key, f"Mean={st.mean(v):.4f}",
              f"Min={min(v):.4f}", f"Max={max(v):.4f}",
              f"SD={st.stdev(v):.4f}" if len(v)>1 else "SD=N/A")
print("TOTAL:", len(files), "PROCESSED:", len(rows),
      "UNVERIFIED:", len(files)-len(rows))
