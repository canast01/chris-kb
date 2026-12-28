---
tags:
  - reference
  - vmware
description: "Example cluster standard: number of hosts, HA, admission control, DRS, EVC and vSAN settings."
---
# Cluster Standard

<div class="kb-summary">
How to set up a vSphere cluster, so that it survives the loss of a host.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: down

a: "Same hardware\nand ESXi build"
b: "HA on, room for\none lost host"
c: "DRS on,\nfully automated"
d: "EVC on"
e: "Test: does it survive\none lost host?"

a -> b -> c -> d -> e
```

## How many hosts?

| Cluster | At least | Better |
|---|---|---|
| With shared storage | 2 | 3 or more, so you stay protected during maintenance |
| vSAN, one site | 3 ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf)) | 4 or more, so vSAN can repair after a failure |
| vSAN, two hosts | 2, **and a witness** somewhere else | For small offices |

## HA

| Setting | Example |
|---|---|
| Host monitoring | On |
| Admission control | On. **Host failures cluster tolerates: 1** |
| Capacity defined by | **Cluster resource percentage** |
| Heartbeat datastores | Automatic, with at least 2 shared datastores. vSAN doesn't count |
| Host isolation | Choose it for your storage and network. For vSAN, Broadcom has its own advice |
| VM monitoring | Test it first. It restarts VMs |

**Let vCenter calculate the percentage.** It depends on the number of hosts:

| Hosts of the same size | Room for one lost host |
|---|---|
| 3 | 33% |
| 4 | 25% |
| 5 | 20% |
| 10 | 10% |

An older version of this page said 25% for three hosts. **That was too little.**

!!! warning "Admission control counts reservations, not real use"
    It can say that all is well while your VMs don't fit. Check with [Capacity planning](../../topics/scenarios/capacity-planning.md).

## DRS

| Setting | Example |
|---|---|
| Automation | Fully automated |
| Migration threshold | The middle setting |
| Keep apart | VMs that replace each other, such as two domain controllers |
| Keep together | Only if there's a good reason |

**Don't use resource pools as folders.** They share out processor and memory, so a pool with many VMs can get less for each one. Use folders and tags to sort VMs.

## EVC

**Turn it on for a new cluster**, even if all hosts are the same. Later, you may need to stop VMs to do it. Use the newest mode that **all** hosts support.

| Processor | Newest EVC mode |
|---|---|
| Intel Cascade Lake | Cascade Lake |
| Intel Ice Lake | Ice Lake |
| Intel Sapphire Rapids | Sapphire Rapids, needs vSphere 8.0 U1 |

Look up others in Broadcom's [EVC list](https://knowledge.broadcom.com/external/article/313545). **vMotion doesn't work between Intel and AMD.**

## vSAN

- A storage policy that survives at least one failure
- Skyline Health is good before you add VMs
- Enough free space for repairs: [vSAN capacity](../../topics/scenarios/vsan-capacity-alarm.md)
- Deduplication, compression and encryption: **decide before you start**. Changing them later can take a long time

## Before you use it

- [ ] All hosts have the same build and see the same datastores and networks
- [ ] vMotion works between all hosts
- [ ] HA and admission control are on
- [ ] **You tested it:** switch off one host, and its VMs start on another
- [ ] Monitoring, backup and logs work
