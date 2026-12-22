---
tags:
  - networking
description: "SNMP polling: read values with snmpget and snmpwalk, useful OIDs for ports, CPU and memory, 64-bit counters, and sensible intervals."
---
# SNMP Polling

<div class="kb-summary">
The monitoring system asks each device at a fixed interval. Use 64-bit counters for network ports, because the old 32-bit ones overflow within seconds on fast ports.

*Applies to: SNMP v2c and v3 · Net-SNMP tools*
</div>

```d2
shape: sequence_diagram

m: "Monitoring system"
d: "Switch"

m -> d: "10:00  Bytes on port 1?"
d -> m: "1,000,000,000"
m -> d: "10:01  Bytes on port 1?"
d -> m: "1,750,000,000"
m -> m: "750 MB in 60 s = 100 Mbit/s"
```

## Commands

The examples use the settings from [`~/.snmp/snmp.conf`](../snmpv3/index.md#test). For version 2c, add `-v2c -c "$COMMUNITY"`.

```bash
# One value
snmpget 10.0.0.1 1.3.6.1.2.1.1.3.0

# Everything below a number
snmpwalk 10.0.0.1 1.3.6.1.2.1.1

# Large tables, faster
snmpbulkwalk 10.0.0.1 1.3.6.1.2.1.31.1.1

# Name from number, number from name (needs the MIB files)
snmptranslate 1.3.6.1.2.1.1.3.0
snmptranslate -On SNMPv2-MIB::sysUpTime.0
```

!!! warning "Don't walk the whole device"
    `snmpwalk` without a number reads thousands of values. On a small switch or a busy router, that can use the CPU for minutes. Always give the part that you need.

## Useful values

| OID | Name | Value |
|---|---|---|
| `1.3.6.1.2.1.1.1.0` | sysDescr | Model and version |
| `1.3.6.1.2.1.1.3.0` | sysUpTime | Time since the SNMP service started, in 1/100 seconds |
| `1.3.6.1.2.1.1.5.0` | sysName | Name |
| `1.3.6.1.2.1.2.2.1.7` | ifAdminStatus | Port is turned on: 1 yes, 2 no |
| `1.3.6.1.2.1.2.2.1.8` | ifOperStatus | Port has a link: 1 yes, 2 no |
| `1.3.6.1.2.1.2.2.1.14` | ifInErrors | Damaged packets received |
| `1.3.6.1.2.1.31.1.1.1.1` | ifName | Port name |
| `1.3.6.1.2.1.31.1.1.1.6` | ifHCInOctets | Bytes received, 64 bits |
| `1.3.6.1.2.1.31.1.1.1.10` | ifHCOutOctets | Bytes sent, 64 bits |
| `1.3.6.1.2.1.31.1.1.1.15` | ifHighSpeed | Speed in Mbit/s |
| `1.3.6.1.2.1.25.3.3.1.2` | hrProcessorLoad | CPU load per core in percent (servers) |
| `1.3.6.1.4.1.9.9.109.1.1.1.1.7` | cpmCPUTotal1minRev | CPU load over 1 minute (Cisco) |

An alarm for a port should need both: turned **on** (`ifAdminStatus` 1) and **no** link (`ifOperStatus` 2). Otherwise, every unused port gives an alarm.

## Why 64 bits?

A 32-bit counter starts again at 0 after about 4.3 billion bytes.

| Port at full load | 32 bits overflow after |
|---|---|
| 100 Mbit/s | 5.7 minutes |
| 1 Gbit/s | 34 seconds |
| 10 Gbit/s | 3.4 seconds |

If it overflows more than once between two questions, the result is wrong and nobody notices. So don't use `ifInOctets` and `ifOutOctets`.

## How often?

| Values | Interval |
|---|---|
| Port state and counters | 1 minute, or 5 minutes for many devices |
| CPU and memory | 1 minute |
| Temperature, power supplies, fans | 5 minutes |
| Model, serial number, port names | Once a day |

If answers are missing, first ask for less: only the ports and values that you use. Then make the interval longer.

## Port numbers can change

The last part of the number is the index of the port (`ifIndex`). After a restart or a new module, the same port can have another index on some devices. Let your monitoring use the port **name** (`ifName`), or keep the index fixed:

```text
! Cisco IOS XE
snmp-server ifindex persist
```

## Sources

- [RFC 2863: The Interfaces Group MIB](https://www.rfc-editor.org/rfc/rfc2863)
- [Net-SNMP: snmpwalk](http://www.net-snmp.org/docs/man/snmpwalk.html)

## See also

- [SNMPv3](../snmpv3/index.md)
- [Monitoring](../monitoring/index.md)
