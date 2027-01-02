---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "Run a stretched or two-node vSAN cluster: the witness, site work, failover tests and fault domains."
---
# vSAN — Stretched and Two-Node

<div class="kb-summary">
Look after the witness, work on a whole site, test a failover, and use fault domains for racks.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

In both designs the data is in two places, and a small **witness** in a third place decides who is right when they lose sight of each other.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Site A or host 1\nall data"
b: "Site B or host 2\nall data"
w: "Witness\nno machine data"
a <-> b: "copies"
a -> w
b -> w
```

Two of the three must see each other. **Lose one, and the machines go on. Lose two, and they stop.**

## Before you begin

- **Access:** rights on the cluster, its hosts and the witness
- **Health first:** Skyline Health is green, all objects are healthy, and nothing is resyncing
- **Backup:** machines that exist only once (no copy in the other site) stop when their site stops

### What the network must do

| Between | Delay (there and back) | Bandwidth |
|---|---|---|
| Site A and site B | under **5 ms** | 10 Gbps or more |
| Two-node: the two hosts | under 1 ms | 10 Gbps. Hybrid: 1 Gbps is allowed |
| Sites and witness, up to 10 hosts per site | under **200 ms** | 2 Mbps per 1,000 components |
| Sites and witness, 11 or more hosts per site | under **100 ms** | 2 Mbps per 1,000 components |
| Two-node and witness | under **500 ms** | 2 Mbps per 1,000 components |

Source: [witness traffic](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/deploying-a-witness-appliance/configure-network-interface-for-witness-traffic.html).

## Check the Cluster

Cluster → Configure → vSAN → **Fault Domains**: both sites and the witness are there. Then Skyline Health → *Stretched cluster*.

```bash
# On a data host. The witness must be in this list
esxcli vsan cluster unicastagent list
# Which adapter carries witness traffic? Then ping through that one
esxcli vsan network list
vmkping -I vmk2 192.0.2.50
```

`vmk2` and the address are examples.

## Deploy a Witness

1. Download the witness appliance from the Broadcom portal. Take the **same version as your hosts**, and the right one: OSA and ESA have **different** appliances.
2. Deploy it on a host **outside** this vSAN cluster, in a third place.
3. Choose the size:

| Size | Up to | OSA | ESA |
|---|---|---|---|
| Tiny | 10 machines, 750 components | 2 vCPU, 8 GB | Not available |
| Medium (*Normal*) | 500 machines, 21,833 components | 2 vCPU, 16 GB | 4 vCPU, 16 GB |
| Large | more than 500, 45,000 components | 2 vCPU, 32 GB | 4 vCPU, 32 GB |
| Extra Large | more than 500, 64,000 components | 6 vCPU, 32 GB | 8 vCPU, 64 GB |

4. Set its address, DNS and time. Add it to vCenter **as a host**, but not in the vSAN cluster.
5. Check its vSAN VMkernel adapter and the routes to both sites.

Source: [witness appliance](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/deploying-a-witness-appliance.html). One witness can serve up to 64 two-node clusters, depending on its size. It serves only **one** stretched cluster.

## Replace a Witness

Is the witness broken? **Don't repair it or restore it. Use a new one.** It holds no machine data. Broadcom also says: no snapshots and no backups of a witness.

1. Deploy a new one, as above.
2. Cluster → Configure → vSAN → Fault Domains → **Change**.
3. Select the new witness, claim its disks, and finish.
4. Wait for the resync, then run Skyline Health again.

All data hosts must be connected, or vCenter refuses. Until it's done, **a second failure stops the machines**. Sources: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/removing-a-witness-host.html), [KB 384420](https://knowledge.broadcom.com/external/article/384420).

For a two-node cluster: right-click the cluster → vSAN → **Assign Shared Witness**.

## Work on a Whole Site

**vSAN 9.1 and later:** Configure → vSAN → Fault Domains → the **…** menu of the site → **Maintenance Mode**. All hosts must be on 9.1.

**Older versions, by hand** (from Broadcom's guide):

1. Skyline Health is green, and the machines follow their policies.
2. Set DRS to **Partially Automated** or **Manual**.
3. Move all machines to the other site with vMotion.
4. Put each host of the site in maintenance mode with **No data migration**.
5. Switch the hosts off, and set DRS back to **Fully Automated**. Do your work.
6. Switch on **all** hosts of the site at about the same time, best within 10 minutes.
7. Take them out of maintenance mode when they are **all** back.
8. Wait for the resync before you move machines back.

!!! danger "Why *No data migration* here, and nowhere else"
    The other site has a full copy, so nothing has to move. This is true **only** for machines with a copy in both sites. Check the policy of every machine first.

Never work on both sites, or on one site and the witness, at the same time. Source: [Stretched Cluster Guide](https://www.vmware.com/docs/vsan-stretched-cluster-guide).

## Test a Failover

The steps above are a **safe test**: the machines move while everything is still running. Check that they work from the other site, above all their network.

A test with a **real cut** stops machines for some minutes, until vSphere HA has started them again. Do it only with approval, a tested backup, and the owners of the machines in the call.

## Two-Node Clusters

- Use **RAID-1** with one failure. RAID-5 and RAID-6 need more hosts
- Maintenance: one host at a time, with **Ensure accessibility**. *Full data migration* can't work, because there is no third data host
- While one host is away, there is **one copy**. Keep it short, and check the witness first
- The witness must be reachable all the time, also through the night when the WAN is being serviced

**Set it up:** create the cluster with both hosts → Configure → vSAN → **Two node vSAN cluster** → select the witness → claim the disks.

## Fault Domains for Racks

In a normal cluster, vSAN doesn't know which hosts share a rack. With fault domains, it puts the copies in **different racks**.

- At least **three** racks, better **four**. With three, vSAN can't repair itself after a rack fails
- To survive 2 failures with RAID-1: **five**
- The same number of hosts in each rack
- A host without a fault domain counts as one of its own. That is allowed

**Create one:** Configure → vSAN → Fault Domains → **+** → a name → the hosts → **Create**.

```powershell
$hosts = Get-VMHost -Name 'esxi-01.example.com', 'esxi-02.example.com' -ErrorAction Stop
New-VsanFaultDomain -Name 'Rack-A' -VMHost $hosts

# Which host is in which rack?
Get-VMHost -Location (Get-Cluster -Name 'VSAN-LON-01') | ForEach-Object {
    [PSCustomObject]@{ Host = $_.Name; Rack = (Get-VsanFaultDomain -VMHost $_).Name }
}
```

A change can start a resync. Hosts **keep** their fault domain when you move them to another cluster. Source: [fault domains](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/expanding-and-managing-a-vsan-cluster/managing-fault-domains-in-vsan-clusters.html).

## Verify

- [ ] Fault Domains shows both sites and the witness, or every rack
- [ ] Skyline Health → *Stretched cluster* is green
- [ ] Nothing is resyncing, and DRS is *Fully Automated* again

## See also

- [Set up a stretched cluster](../../../../../storage/runbooks/vsan-stretched-cluster-setup.md)
- [Procedures](procedures.md)
- [Storage policies](storage-policies.md)
- [Health Checks](health-checks.md)
