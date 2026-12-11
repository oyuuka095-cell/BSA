// Equivalent validation query: count field records per measurement, not packets.
from(bucket: "network-metrics")
  |> range(start: -1m)
  |> map(fn: (r) => ({_measurement: r._measurement, _value: 1}))
  |> group(columns: ["_measurement"])
  |> sum(column: "_value")
  |> group()
  |> sort(columns: ["_value"], desc: true)
