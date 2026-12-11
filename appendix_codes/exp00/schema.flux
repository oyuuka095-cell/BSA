// Reusable schema query; bucket confirmed in Explore.
import "influxdata/influxdb/schema"
schema.measurements(bucket: "network-metrics", start: -7d)
