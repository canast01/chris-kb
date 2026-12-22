---
tags:
  - networking
description: "SNMP is the primary protocol for collecting metrics from network devices, storage arrays, and infrastructure components that do not expose native..."
---
# SNMP in Monitoring

<div class="kb-summary">
SNMP is the primary protocol for collecting metrics from network devices, storage arrays, and infrastructure components that do not expose native Prometheus endpoints. This page covers integrating SNMP with the main monitoring platforms.
</div>

## Architecture

```d2
direction: down

dev: "Switches, routers\nstorage, UPS" {shape: rectangle}
col: "Collector\nSNMP exporter or NMS" {shape: rectangle}
trap: "Trap receiver" {shape: rectangle}
mon: "Monitoring system\nPrometheus, Zabbix, LibreNMS" {shape: rectangle}
out: "Dashboards and alerts" {shape: rectangle}

col -> dev: "polls on UDP 161"
dev -> trap: "sends traps to UDP 162"
col -> mon
trap -> mon
mon -> out
```

## Prometheus + SNMP Exporter

```bash
# Install SNMP exporter
wget https://github.com/prometheus/snmp_exporter/releases/download/v0.26.0/snmp_exporter-0.26.0.linux-amd64.tar.gz
tar xzf snmp_exporter-*.tar.gz
install -m 755 snmp_exporter-*/snmp_exporter /usr/local/bin/

# Systemd unit
cat > /etc/systemd/system/snmp_exporter.service <<EOF
[Unit]
Description=Prometheus SNMP Exporter
After=network.target
[Service]
ExecStart=/usr/local/bin/snmp_exporter --config.file=/etc/snmp_exporter/snmp.yml
Restart=on-failure
[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now snmp_exporter
```

```yaml
# prometheus.yml — scrape SNMP targets
scrape_configs:
  - job_name: snmp_network
    static_configs:
      - targets:
          - 10.0.0.1   # switch
          - 10.0.0.2   # router
    metrics_path: /snmp
    params:
      module: [if_mib]
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: localhost:9116   # SNMP exporter
```

## Zabbix SNMP Configuration

```bash
# Add SNMP host in Zabbix:
# Configuration → Hosts → Create host
# Interface: SNMP, IP: <device-ip>, Port: 161
# SNMP version: SNMPv3
# SNMP community / credentials: <configured above>

# Apply template:
# Templates: "Template Net Cisco IOS SNMPv2" or similar

# Verify:
# Monitoring → Latest data → filter by host → check ifOperStatus, CPU, memory
```

## LibreNMS SNMP Setup

```bash
# Add device
lnms device:add <device-ip> --community <community> --version v2c
# or SNMPv3:
lnms device:add <device-ip> --version v3 \
  --v3-username <user> --v3-authalgo SHA --v3-authpw <authpass> \
  --v3-cryptoalgo AES --v3-cryptopw <privpass>

# Poll immediately
lnms device:poll <device-ip>

# Check SNMP status in UI:
# Devices → <device> → Overview — if SNMP not responding, shows alert
```


```text title="Expected output"
Adding device 192.168.1.42...
Device 192.168.1.42 added successfully (ID: 1247)
Discovering SNMP data...
SNMP discovery completed: 15 OIDs polled
Device added to database.

Polling device 192.168.1.42...
Polling completed in 2.34s
Interfaces: 8 discovered
System uptime: 45 days, 3:22:15
Memory usage: 62%
CPU load: 18%
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SNMP request timeout for 192.168.1.42` | Verify the device IP is reachable with `ping 192.168.1.42` and confirm the SNMP community string or v3 credentials are correct. |
    | `Authentication failed for SNMPv3 user '<user>'` | Ensure the v3-username, v3-authalgo, and v3-authpw parameters match the device's SNMP configuration exactly. |
    | `Device 192.168.1.42 already exists in database` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
## Trap Integration

### Zabbix — SNMP Trap Receiver

```bash
# /etc/zabbix/zabbix_server.conf
SNMPTrapperFile=/var/log/snmptrap/snmptrap.log
StartSNMPTrapper=1

# Configure snmptrapd to forward to Zabbix
# /etc/snmp/snmptrapd.conf
perl do "/usr/share/doc/zabbix-server-mysql/snmptrap.pl";
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Can't open perl script "/usr/share/doc/zabbix-server-mysql/snmptrap.pl": No such file or directory` | Verify the snmptrap.pl script exists at the correct path or adjust the path in snmptrapd.conf to match your Zabbix installation directory. |
    | `/etc/snmp/snmptrapd.conf: line 1: perl: command not found` | Install Perl with `apt-get install perl` (Debian/Ubuntu) or `yum install perl` (RHEL/CentOS), or use the correct syntax for snmptrapd configuration. |
    | `Permission denied` | Ensure the snmptrapd process runs with sufficient permissions to read snmptrap.pl and write to /var/log/snmptrap/snmptrap.log. |
### Prometheus Alertmanager Trap Receiver

Use `snmp_notifier` or configure snmptrapd to write to a file that the node exporter's textfile collector reads.

## Key Metrics to Poll per Device Type

| Device | Key OIDs / MIBs |
|---|---|
| Network switch | IF-MIB (interfaces), EtherLike-MIB (errors), ENTITY-MIB (chassis) |
| Router | IF-MIB, IP-MIB (routing), BGP4-MIB |
| Linux server | HOST-RESOURCES-MIB, UCD-SNMP-MIB |
| UPS (APC) | PowerNet-MIB |
| Storage array | Vendor MIB (Pure, NetApp, Dell) |

## Common Issues

| Symptom | Cause | Check |
|---|---|---|
| SNMP exporter returns no metrics | Target unreachable or wrong module | `curl http://localhost:9116/snmp?target=<ip>&module=if_mib` |
| Zabbix item shows `Not supported` | OID not available on device | Verify OID with `snmpget` |
| High poll latency | Too many targets at short intervals | Increase scrape interval; use GETBULK |
| Trap not processed | Trap receiver not listening or community mismatch | `tcpdump -i any udp port 162` |
