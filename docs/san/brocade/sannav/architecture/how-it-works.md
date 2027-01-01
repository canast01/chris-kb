---
tags:
  - architecture
  - san
description: "How SANnav finds your switches, collects alerts and performance data, and what still works when it is down."
---
# Brocade SANnav — How It Works

<div class="kb-summary">
How SANnav finds your switches, collects alerts and performance data, and what still works when it is down.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "You, in the browser"
n: "SANnav"
w: "Brocade switches"
a -> n: "HTTPS"
n -> w: "asks and changes"
w -> n: "alerts and\nperformance data"
```

SANnav is only the **control desk**. The data between servers and storage goes through the switches, never through SANnav.

**If SANnav is down, storage traffic normally keeps going.** The zones are stored on the switches. But you get no alerts through it, and the charts have a gap. So let important switches also send their logs straight to your log tool.

## How a Fabric Gets In

1. You enter the address and the login of **one** switch, the *seed switch*.
2. SANnav asks it for the rest of the fabric and adds all its switches.
3. If the seed switch can't be reached two times, SANnav tries to choose another one by itself. It records event `SSMP-DISC-3013` when it loses the switch, and `SSMP-DISC-3009` when it changes to another.

**Using FC routing?** Add the backbone fabric and each edge fabric separately. SANnav doesn't find one through the other.

Source: [discovery](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-0x/Monitoring/v26396502.html).

## How Data Arrives

| What | How | Port on SANnav |
|---|---|---|
| Alerts | SNMP traps and syslog | 162 UDP, and 6514 or 514 |
| Performance data | The switch sends a stream (Fabric OS 9.0.1 and later) | 18082 and 19094 (19095 for IPv6) |
| Settings and state | SANnav asks the switch | None. It goes out to 443, 22 and 161 on the switch |

**This explains a common puzzle:** alerts arrive, but the charts stay empty. Then it's usually port 18082 or 19094, because performance data takes its own way. All ports: [Ports](ports.md).

Source: [when performance data is missing](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-0x/v26513544/troubleshooting-snmp-and-telemetry-failures.html).

## What's Inside

SANnav consists of many small services in containers, all on one server. You start and stop them together, with SANnav's own tools. **Don't change single containers.** See [Procedures](../operations/procedures.md).

You get it as a ready-made VM (OVA), or install it on your own Linux server.

## Management Portal or Global View?

| | Management Portal | Global View |
|---|---|---|
| Job | Manages switches | Shows several portals together |
| Needed? | Yes | Only if you have several portals |
| Size | Up to 15,000 switch ports | Up to 20 portals |

Sizes for the server: [Architecture](index.md#size-of-the-management-portal-version-301).

Source: [the two products](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v24250417.html).

## If the Server Is Lost

SANnav has a **disaster recovery** function with a second server on standby. Without it, you install SANnav again and restore the backup. A backup on the same server doesn't help you then. See [Backup & Restore](../operations/backup-restore.md).

## Which Switches?

SANnav 3.0.1 manages Gen 6, Gen 7 and Gen 8 switches, and a few Gen 5 extension models. Each needs a minimum version of Fabric OS. Check the table in the [release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes) **before** you upgrade SANnav or a switch. Models: [Fabric OS](../../fabric-os/index.md#models).

It doesn't replace the command line of the switches. For some repairs you still need it.

## See also

- [Brocade SANnav — Design Standards](design-standards.md)
- [Brocade SANnav — Integrations](integrations.md)
- [Fabric OS — How It Works](../../fabric-os/architecture/how-it-works.md)
