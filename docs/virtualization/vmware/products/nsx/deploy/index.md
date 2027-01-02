---
tags:
  - deployment
  - nsx
  - vmware
  - networking
search:
  boost: 1.5
description: "Build NSX step by step: three managers, hosts, Edge nodes, the connection to your network, the first segment and the firewall."
---
# NSX Deployment

<div class="kb-summary">
Three managers first, then the hosts, then the Edge nodes and the way out. Test after each step.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "1. Addresses, MTU"
m: "2. Three managers"
h: "3. Hosts"
e: "4. Edge nodes"
g: "5. Way out with BGP"
s: "6. First segment"
f: "7. Firewall"
p -> m -> h -> e -> g -> s -> f
```

**With VCF,** the installer makes the managers and prepares the hosts. Then start at step 4.

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: How to Deploy and Create a VMware NSX-T Management Cluster](https://www.youtube.com/watch?v=RNrzwpiR-Zs){ .md-button }
<!-- /video-link -->

- **Access:** *Administrator* in vCenter
- **Ready:** hosts in a cluster with a distributed switch (VDS), and a person from the network team
- **Versions:** ESXi, vCenter and NSX [work together](../architecture/design-standards.md)

!!! warning "A wrong firewall rule can stop every machine"
    Build and test the network first. Make block rules last, one application at a time.

## 1. Addresses and MTU

Write this down before you start:

| For | You need |
|---|---|
| Managers | Three addresses, plus one shared address (VIP). DNS in both directions |
| Tunnels of the hosts | A VLAN, and two addresses per host |
| Tunnels of the Edge nodes | **Another** VLAN, and two addresses per node |
| Connection to the routers | Two VLANs, with one address per Edge node in each |
| BGP | Both AS numbers, and a password |

**MTU:** the tunnels need at least 1600. Broadcom recommends **1700 or more,** on the VDS and on every switch port. 9000 is best for speed, if the whole network has it.

Source: [Broadcom, MTU](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/advanced-network-management/administration-guide/transport-zones-and-transport-nodes/mtu-guidance.html).

## 2. Three Managers

| Size | vCPU | Memory | Disk | For |
|---|---|---|---|---|
| Small | 4 | 16 GB | 300 GB | Only tests |
| **Medium** | 6 | 24 GB | 300 GB | Up to 128 hosts |
| Large | 12 | 48 GB | 300 GB | More |

Follow [Build a new manager cluster](../operations/install-upgrade.md#build-a-new-manager-cluster). It includes vCenter, the shared address and the backup.

**Check:** *System → Appliances* shows three managers, and the cluster is *Stable*.

Source: [Broadcom, sizes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/nsx-manager-and-host-transport-node-system-requirements.html).

## 3. Hosts

1. **Networking → IP Address Pools:** make a pool for the tunnels of the hosts.
2. **System → Fabric → Transport Zones:** make one *overlay* zone, and one *VLAN* zone for the Edge nodes.
3. **System → Fabric → Profiles → Uplink Profiles:** enter the tunnel VLAN. Leave the MTU empty to use the one of the VDS.
4. **System → Fabric → Hosts → Transport Node Profile:** choose the VDS, the overlay zone, the uplink profile and the pool.
5. On the cluster, choose **Configure NSX**, and the new profile. Start with a **test cluster**.

**Check:** every host shows *Success*. Then [test the tunnels](../operations/procedures.md#add-a-host-to-nsx) between the hosts.

## 4. Edge Nodes

Edge nodes connect NSX with the rest of your network. You need **two, on two different hosts.**

| Size | vCPU | Memory | For |
|---|---|---|---|
| Medium | 4 | 8 GB | Less than 2 Gbps |
| **Large** | 8 | 32 GB | 2 to 10 Gbps |
| Extra Large | 16 | 64 GB | More, and special firewall features |

1. Make an address pool and an uplink profile for the Edge tunnels, with **their own VLAN**.
2. **System → Fabric → Nodes → Edge Transport Nodes → Add Edge Node.** Choose the size and the addresses.
3. Add **both** zones: the VLAN zone, and the **same overlay zone as the hosts.** With another overlay zone, the machines can't reach the Edge node.
4. Do it again for the second node, on another host.
5. **Edge Clusters → Add:** put both nodes in.
6. In vCenter, make a DRS rule that keeps the two nodes apart.

**Check:** both nodes show *Success*, and their tunnels are up.

Source: [Broadcom, Edge sizes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/advanced-network-management/administration-guide/installing-nsx-edge/edge-vm-system-requirements.html).

## 5. The Way Out

1. **Networking → Segments:** make one VLAN segment for each router connection, in the VLAN zone.
2. **Networking → Tier-0 Gateways → Add.** Choose the Edge cluster, and the mode:
    - *Active-Active:* more speed, but no NAT or VPN on it
    - *Active-Standby:* simple, and NAT and VPN work
3. Add an *external interface* for each Edge node and each VLAN.
4. Set up [BGP](../operations/procedures.md#connect-to-the-physical-network-with-bgp) with the network team.
5. **Route Re-distribution:** choose the connected networks of Tier-1. **Without this, nobody outside finds your machines.**

**Check:** on both Edge nodes, all neighbors are `Established`. Then turn off one node: the connection must go on.

## 6. The First Segment

1. [Add a Tier-1 gateway](../operations/procedures.md#add-a-tier-1-gateway), connected to the Tier-0.
2. [Create a segment](../operations/procedures.md#create-a-segment).
3. Put two test machines on it, **on different hosts**.

**Test in this order.** The first test that fails shows you where the problem is:

| From a test machine, ping | It fails? Look at |
|---|---|
| Its gateway | The segment and the host |
| The other machine | Tunnels and MTU |
| A machine on another segment | The Tier-1 gateway |
| Something outside | Route advertisement, BGP, the firewall outside |

[Traceflow](../operations/procedures.md#test-with-traceflow) shows the exact place.

## 7. The Firewall

1. Put **vCenter** on the exclusion list: Security → Distributed Firewall → Actions → Exclusion List. Then a wrong rule can't lock you out.
2. Look at the last rule, the *default* rule. Check what it does today. **Don't set it to block now.**
3. Allow what everybody needs: DNS, time, sign-in, monitoring, backup.
4. Then protect [one application](../operations/procedures.md#add-a-firewall-rule) after the other. Turn on logging first, and look for missing rules.

More: [Roll out small firewall zones](../../../topics/scenarios/nsx-microsegmentation-rollout.md).

## Verify

- [ ] Three managers, on three hosts, and the cluster is *Stable*
- [ ] All hosts and Edge nodes show *Success*
- [ ] All four ping tests work
- [ ] The network survives the loss of one Edge node
- [ ] The first [backup](../operations/backup-restore.md#set-up-backups) is complete, and you know its password

## See also

- [NSX — Design Standards](../architecture/design-standards.md)
- [NSX — Procedures](../operations/procedures.md)
- [NSX — Common Issues](../troubleshooting/common-issues.md)
