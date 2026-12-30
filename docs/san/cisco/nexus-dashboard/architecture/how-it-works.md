---
tags:
  - architecture
  - san
description: "What Nexus Dashboard does, its node types and two networks, how it talks to MDS switches, and what stops when it fails."
---
# Cisco Nexus Dashboard — How It Works

<div class="kb-summary">
What Nexus Dashboard does, and what happens when it stops.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
u: "You, or a script"
n: "Nexus Dashboard cluster" {
  a: "Node 1"
  b: "Node 2"
  c: "Node 3"
}
s: "MDS switches"
h: "Hosts"
t: "Storage"
u -> n: "HTTPS"
n -> s: "SSH, SNMP, HTTPS"
s -> n: "telemetry"
h <-> s: "storage traffic"
s <-> t: "storage traffic"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.


## It Isn't in the Storage Path

Nexus Dashboard manages the switches. **Storage traffic never goes through it.** If the whole cluster stops, hosts keep their storage, and you can still manage each switch with SSH.

You do lose the web interface, alerts, history and scheduled backups until it's back.

## One Product Since 4.1.1

| Older name | What it did | Now |
|---|---|---|
| Fabric Controller (NDFC), before that DCNM | Manages fabrics and zones | Part of Nexus Dashboard |
| Insights (NDI) | Finds problems and shows trends | Part of Nexus Dashboard |
| Orchestrator (NDO) | Connects several ACI sites | Part of Nexus Dashboard |

You don't install, set up or upgrade them separately any more. [Cisco's overview](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-deployment-overview-and-requirements.html)

## Nodes

| Type | Job | How many |
|---|---|---|
| Primary | Runs the cluster | 1 or 3 |
| Secondary | Adds capacity | Up to 3. **Only when you first deploy** |
| Standby | Waits to replace a failed primary | Up to 2. Virtual clusters can only have them in some cases |

With three primary nodes, one can fail. With two down, the cluster stops working and needs a manual recovery. **With one node, there's nothing to take over.**

## Two Networks

| Network | Ports on the node | Used for |
|---|---|---|
| **Management** | `mgmt0` and `mgmt1` together | Web interface, SSH, DNS, time, sign-in servers, uploads |
| **Data** | `fabric0` and `fabric1` together | Traffic between nodes, telemetry, connections to fabrics |

These are the names on a virtual node. For LAN fabrics, the two networks **must** be in different subnets. For SAN they can share one.

## How It Learns About Your SAN

1. You give it the address of one switch, the **seed switch**
2. It finds the other switches from there
3. It refreshes the inventory every 5 minutes
4. With **SAN Insights**, the switches also stream details about each storage conversation. This needs a licence on the switch

## See also

- [Ports](ports.md)
- [Design Standards](design-standards.md)
- [Cisco MDS — Architecture](../../mds/architecture/index.md)
