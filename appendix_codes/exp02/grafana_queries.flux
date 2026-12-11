// Run each query separately. Grafana: set the absolute time range for one run.
// SNMP Gi2 RX: stored counter (no aggregation)
from(bucket: "network-metrics")
  |> range(start: v.timeRangeStart, stop: v.timeRangeStop)
  |> filter(fn: (r) => r._measurement == "snmp_interfaces" and r.ifName == "Gi2" and r.source == "192.168.100.1" and r._field == "ifHCInOctets")

// MDT Gi2 RX: stored counter (no aggregation)
from(bucket: "network-metrics")
  |> range(start: v.timeRangeStart, stop: v.timeRangeStop)
  |> filter(fn: (r) => r._measurement == "Cisco-IOS-XE-interfaces-oper:interfaces/interface" and r.name == "GigabitEthernet2" and r.source == "R1" and r.subscription == "100" and r._field == "statistics/in_octets")
