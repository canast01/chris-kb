---
tags:
  - architecture
  - san
description: "Choose a Nexus Dashboard cluster for SAN: verified limits for switches and ports, server sizes, delay limits, names and accounts."
---
# Cisco Nexus Dashboard — Design Standards

<div class="kb-summary">
How to choose the size, place and names of a cluster.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
q1: "More than 80 switches\nor 20,000 ports?" {shape: diamond}
q2: "Must it survive\na failed node?" {shape: diamond}
q3: "SAN Insights?" {shape: diamond}
one: "1 node"
app: "3 app nodes"
data: "3 data nodes,\nor physical"
q1 -> q3: "Yes"
q1 -> q2: "No"
q2 -> q3: "Yes"
q2 -> one: "No"
q3 -> app: "No"
q3 -> data: "Yes"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.


## How Big?

These are Cisco's tested limits for SAN in 4.3.1:

| Cluster | Without SAN Insights | With SAN Insights |
|---|---|---|
| 1 virtual app node | 80 switches, 20,000 ports | 40 switches, 10,000 ports |
| 1 virtual data node, or 1 physical | 80 switches, 20,000 ports | 80 switches, 20,000 ports |
| 3 virtual app nodes | 160 switches, 40,000 ports | 80 switches, 20,000 ports |
| 3 virtual data nodes, or 3 physical | 160 switches, 40,000 ports | 160 switches, 40,000 ports |

SAN Insights also has a limit for the number of storage conversations. See [Cisco's scale guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/scalability/cisco-nexus-dashboard-verified-scalability-431.html).

- **For production, use three nodes.** One node has nothing to take over from it
- It manages up to 24 fabrics by default. You can raise that to 160 in **Admin > System Settings > Fabric management > Discovery**
- Plan for the size in three years. **You can't add secondary nodes later**

For LAN fabrics, use Cisco's [sizing tool](https://www.cisco.com/c/dam/en/us/td/docs/dcn/tools/nd-sizing/index.html).

## Virtual Nodes

| | App node | Data node |
|---|---|---|
| Processors | 16 vCPU, 17,600 MHz reserved | 32 vCPU, 35,200 MHz reserved |
| Memory | 64 GB, reserved | 128 GB, reserved |
| Disk | 500 GB and 50 GB | 3 TB SSD and 50 GB |

- **Put each node on a different ESXi host.** Otherwise one broken server can stop the cluster
- **Don't share processors or memory.** The reservations are required
- Data nodes need fast SSDs: 93,000 random reads and 31,000 random writes per second
- ESXi 7.0 to 7.0.3, 8.0, 8.0.2, 8.0.3 and 9.0.2 are supported

Source: [Deploying in VMware ESX](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-deploying-in-vmware-esx.html).

## Delay on the Network

| Between | Most allowed |
|---|---|
| Nodes of one cluster | 50 ms |
| Nodes and switches | 150 ms |
| Two connected clusters | 500 ms |

Source: [Prerequisites](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-prerequisites.html).

## Names and Addresses

These are our suggestions, not Cisco's rules:

| Object | Pattern | Example |
|---|---|---|
| Node | `nd-<site>-<number>` | `nd-dc1-1` |
| Fabric | `<site>-fabric-<letter>` | `dc1-fabric-a` |
| Account on the switches | One account only for Nexus Dashboard | `svc-nd` |

- Keep fabric **A** and fabric **B** as separate fabrics, and never change both on the same day
- Check that the internal networks (`172.17.0.0/16` and `100.80.0.0/16` by default) aren't used in your company. **Choose them before you install**
- Reserve the extra addresses for [SAN Insights](ports.md#extra-addresses)

## See also

- [Deploy](../deploy/index.md)
- [Ports](ports.md)
- [Hardening](../security/hardening.md)
