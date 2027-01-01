---
tags:
  - architecture
  - san
description: "What Cisco DCNM does for a SAN, what still works when it fails, how it is built, and how the move to Nexus Dashboard goes."
---
# Cisco DCNM — How It Works

<div class="kb-summary">
What Cisco DCNM does for a SAN, what still works when it fails, how it is built, and how the move to Nexus Dashboard goes.

*Applies to: Cisco DCNM 11.5 (no longer supported) with MDS switches*
</div>

!!! danger "No longer supported"
    Cisco ended support for DCNM 11.5 on **30 April 2026**. Plan the move to [Nexus Dashboard](../../nexus-dashboard/index.md).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "You, in the browser"
d: "DCNM"
m: "MDS switches"
s: "Servers and storage"
a -> d: "HTTPS"
d -> m: "settings: SSH, SNMP"
m -> d: "alarms: SNMP, syslog"
s <-> m: "data"
```

DCNM is only the **control desk**. The data goes through the switches, never through DCNM.

**If DCNM fails, servers still reach their storage.** The zones are stored on the switches. Until DCNM is back, you have no overview, no alarms from it and no history. You can change zones on the command line of the switches.

## What It Does

1. **Finds** the switches and draws the map.
2. **Changes** zones, aliases and VSANs, and sends them to the switches.
3. **Listens** for alarms and measures the traffic.
4. **Reports** what's there and what has changed.

!!! warning "Two ways to change zones"
    If one person uses DCNM and another the command line, one can overwrite the other. Agree on one way. *Enhanced* zoning helps, because it locks the fabric while someone is making a change.

## How It Can Be Built

| Form | Installed as | If one server fails |
|---|---|---|
| Single server | Windows, Linux or appliance (OVA/ISO) | DCNM is down |
| **Native HA** | Two appliances (OVA/ISO) only | The second one takes over. Each has its own built-in database, and they're kept the same all the time |
| **Federation** | Windows or Linux servers that share one database | Another server takes over its fabrics. The shared database must be up |

Sources: [Native HA](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/ipfm/cisco-dcnm-ipfm-install-and-upgrade-guide-1154/installing_cisco_dcnm.html), [Federation](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154.pdf).

## Size, for SAN

| | CPU | Memory | Disk |
|---|---|---|---|
| Small, for a lab | 8 | 24 GB | 500 GB |
| Large, for production | 16 | 32 GB | 500 GB |
| With SAN Insights (not on Windows) | 32 | 128 GB | 2 TB |

Source: [Cisco's guide for 11.5(4)](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/overview.html).

## Ports

| From | To | Port |
|---|---|---|
| Browser | DCNM | 443 |
| DCNM | Switches | 22 (SSH), 161 UDP (SNMP) |
| Switches | DCNM | 162 UDP (SNMP traps), 514 UDP (syslog) |

Your installation may use more. See [Ports](ports.md).

## Moving to Nexus Dashboard

You **can't upgrade in place**. Cisco's way:

1. Bring DCNM to **11.5(4)**, if your target version needs it.
2. Make a backup with Cisco's migration tool **for that target version**.
3. Build a new Nexus Dashboard.
4. Restore the backup there. A SAN installation becomes *SAN Controller*.

The switches keep running during all of this. Save their settings first anyway. What Nexus Dashboard needs: [How It Works](../../nexus-dashboard/architecture/how-it-works.md).

Source: [moving from DCNM](https://www.cisco.com/c/en/us/td/docs/dcn/nd/3x/deployment/cisco-nexus-dashboard-and-services-deployment-guide-321/nd-deploy-upgrade-dcnm-32x.html).

## See also

- [Cisco DCNM — Design Standards](design-standards.md)
- [Cisco DCNM — Backup & Restore](../operations/backup-restore.md)
- [Cisco MDS — How It Works](../../mds/architecture/how-it-works.md)
