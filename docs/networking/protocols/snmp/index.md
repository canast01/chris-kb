---
title: SNMP
tags:
  - networking
description: "SNMP explained: read values from network devices and storage, receive alarms, and choose between version 2c and version 3."
---

# SNMP

<div class="kb-summary">
With SNMP, a monitoring system reads values from devices, and devices report alarms. Use version 3 with encryption for everything new.

*Applies to: network devices · storage · UPS · Linux with Net-SNMP 5.8 and later*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="polling/"><strong>Polling</strong><span>Read values, useful OIDs, and how often.</span></a>
<a class="kb-card" href="traps/"><strong>Traps</strong><span>Alarms that a device sends by itself.</span></a>
<a class="kb-card" href="snmpv3/"><strong>SNMPv3</strong><span>Users, passwords and encryption.</span></a>
<a class="kb-card" href="communities/"><strong>Communities</strong><span>The old way, and how to limit its risk.</span></a>
<a class="kb-card" href="monitoring/"><strong>Monitoring</strong><span>Prometheus, Zabbix and others.</span></a>
</div>

## In one picture

```d2
direction: down

m: "Monitoring system"
d: "Device\n(SNMP agent)"

m -> d: "Question: UDP 161\nHow many bytes on port 1?"
d -> m: "Answer"
d -> m: "Alarm: UDP 162\nPort 1 is down"
```


## Terms

| Term | Meaning |
|---|---|
| OID | The number of a value, such as `1.3.6.1.2.1.1.3.0` for the uptime |
| MIB | A file that gives names to these numbers |
| Community | A shared password in versions 1 and 2c, sent as plain text |
| Trap | An alarm without confirmation |
| Inform | An alarm that the receiver confirms |

## Versions

| | v1 | v2c | v3 |
|---|---|---|---|
| Sign-in | Community | Community | User and password |
| Encryption | No | No | Yes, at the level `authPriv` |
| Large tables in one request | No | Yes | Yes |
| 64-bit counters | No | Yes | Yes |
| Use it | No | Only if a device can't do v3 | **Yes** |

## Rules

1. **Reading only.** Monitoring never needs the right to write.
2. **Only from the monitoring system.** Limit access with an access list on the device.
3. **No default names** such as `public` and `private`.
4. **Traps in addition to polling, not instead of it.** A device without power doesn't send a trap.

## Troubleshooting

| Problem | Likely cause | First step |
|---|---|---|
| `Timeout: No Response` | Wrong community, access list, firewall, or the service is off | `tcpdump` on the monitoring system: does an answer come back? |
| `Authentication failure` (v3) | Wrong password or algorithm | Compare both with the device |
| `Unknown user name` (v3) | The user doesn't exist on this device | [SNMPv3](snmpv3/index.md) |
| `No Such Object available` | The device doesn't have this value, or the user may not see it | `snmpwalk` one level higher |
| Only numbers, no names | The MIB files are missing on your computer | Install them, or use the numbers |
| Values are missing for a short time | The device answers too slowly | [Longer interval](polling/index.md#how-often) |

A wrong community looks the same as a firewall that blocks: there's no answer at all.

## Sources

- [Net-SNMP documentation](http://www.net-snmp.org/docs/man/)
- [Cisco: Secure SNMP](https://www.cisco.com/c/en/us/support/docs/ip/simple-network-management-protocol-snmp/20370-snmpsecurity-20370.html)
