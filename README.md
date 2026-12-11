# BSA — SNMP vs Streaming Telemetry

Bachelor's research: **Сүлжээний телеметрийн өгөгдлийг InfluxDB болон Grafana ашиглан цуглуулах, бодит хугацааны горимд ажиллуулах нь**.

Cisco IOS-XE, SNMP polling, Streaming Telemetry (MDT), Telegraf, InfluxDB and Grafana are used to compare sample intervals, counter updates, throughput agreement, completeness and monitoring overhead.

## Provenance and limitations

The repository contains only files actually available in the thesis source archive. Some EXP-00 scripts are reconstructed from recorded commands; EXP-01 analysis is an older archived version, and several later experiments have `workflow.txt` files rather than original execution scripts. These distinctions must not be interpreted as independently verified end-to-end reproducibility. Do not publish private lab credentials, tokens or raw PCAPs.

## Experiments

EXP-00 environment, EXP-01 baseline, EXP-02 sampling, EXP-03 completeness/timing, EXP-04 throughput, EXP-05 statistics, EXP-06 constant load, EXP-07 step load, EXP-08 burst, EXP-09 overhead, EXP-10 resource utilization, EXP-11 recovery, EXP-12 integrated analysis.

Data and code were prepared from the project's previously archived files; sensitive information should be reviewed before any new server-side sources are added.
