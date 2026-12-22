---
tags:
  - networking
description: "Connect SNMP to Prometheus with snmp_exporter and to Zabbix: working configuration, credentials, alarms that make sense, and how to test."
---
# SNMP in Monitoring

<div class="kb-summary">
Monitoring systems use SNMP for devices where you can't install an agent. Test with snmpget from the monitoring system first, and only then set up the tool.

*Applies to: Prometheus with snmp_exporter 0.23 and later · Zabbix 6 and 7*
</div>

```d2
direction: right

s: "Switch, storage, UPS"
e: "snmp_exporter\nport 9116"
p: "Prometheus"
a: "Alertmanager"
z: "Zabbix server\nor proxy"

p -> e: "HTTP: ask 10.0.0.1"
e -> s: "SNMP: UDP 161"
p -> a: "alarm"
z -> s: "SNMP: UDP 161"
```

## Prometheus

`snmp_exporter` translates. It has two separate parts in its configuration since version 0.23:

- **module**: which values, for example `if_mib` for network ports
- **auth**: how to sign in

Keep the credentials in a file of their own:

```yaml
# /etc/snmp_exporter/auth.yml   (chmod 640, only for the exporter's user)
auths:
  monitor_v3:
    version: 3
    username: monitor
    security_level: authPriv
    auth_protocol: SHA256
    password: <password1>
    priv_protocol: AES
    priv_password: <password2>
```

```bash
snmp_exporter --config.file=/etc/snmp_exporter/snmp.yml --config.file=/etc/snmp_exporter/auth.yml
```

```yaml
# prometheus.yml
scrape_configs:
  - job_name: snmp
    scrape_interval: 60s
    scrape_timeout: 30s
    metrics_path: /snmp
    params:
      module: [if_mib]
      auth: [monitor_v3]
    static_configs:
      - targets: ["10.0.0.1", "10.0.0.2"]
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: 127.0.0.1:9116
```

Test one device. The quotes are necessary because of the `&`:

```bash
curl -s "http://127.0.0.1:9116/snmp?target=10.0.0.1&module=if_mib&auth=monitor_v3" | head
```

The large file `snmp.yml` is made by the **generator** of the project from MIB files. Don't write it by hand. For your own values, change `generator.yml` and run the generator.

!!! warning "The exporter has no sign-in of its own"
    Whoever reaches port 9116 can use your credentials to ask any device. Let it listen only on `127.0.0.1`, or limit it in the firewall.

### Two useful alarms

```yaml
groups:
  - name: snmp
    rules:
      - alert: DeviceNotReachable
        expr: up{job="snmp"} == 0
        for: 5m
      - alert: PortDown
        expr: ifAdminStatus == 1 and ifOperStatus == 2 and changes(ifOperStatus[1h]) > 0
        for: 2m
```

The second one only reports ports that had a link within the last hour.

## Zabbix

1. **Data collection > Hosts > Create host**. Add an interface of the type **SNMP** with port 161.
2. Choose **SNMPv3** and `authPriv`. Put the passwords into **secret** macros such as `{$SNMP.AUTH}`.
3. Add a template that fits the device. There are templates for many manufacturers, and `Network Generic Device by SNMP` for all others.
4. Look under **Monitoring > Latest data** after some minutes.

For traps, Zabbix reads a file that `snmptrapd` writes. You need `StartSNMPTrapper=1` and `SNMPTrapperFile=` in `zabbix_server.conf`, and the same path in the script `zabbix_trap_receiver.pl`.

## What to watch

| Device | Values |
|---|---|
| Switch | Port state, errors, load over 80%, CPU, temperature, power supplies |
| Router | Also the BGP neighbors |
| UPS | On battery, remaining minutes, load, "replace battery" |
| Storage | Free space, failed disks. Better through the manufacturer's API, if there is one |

## Problems

| Problem | Cause |
|---|---|
| `Unknown auth` | The name in `auth=` isn't in `auth.yml` |
| Works with `snmpget` on your computer, not here | The access list doesn't have the address of the monitoring system |
| `context deadline exceeded` | The device is slow. Ask for fewer values, or raise `scrape_timeout` |
| Zabbix shows "Not supported" | The device doesn't have this value |
| Load over 100%, or strange peaks | 32-bit counters. Use [ifHC values](../polling/index.md#why-64-bits) |

## Sources

- [snmp_exporter](https://github.com/prometheus/snmp_exporter)
- [Zabbix: SNMP agent](https://www.zabbix.com/documentation/current/en/manual/config/items/itemtypes/snmp)

## See also

- [Polling](../polling/index.md)
- [Traps](../traps/index.md)
