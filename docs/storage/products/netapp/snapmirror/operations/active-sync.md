---
tags:
  - netapp
  - operations
description: "SnapMirror active sync (formerly SM-BC): requirements, Mediator, limits, setup, planned failover, what happens after an automatic failover, and what to check."
---
# SnapMirror — Active Sync

<div class="kb-summary">
Two sites with the same data. If one fails, the other takes over by itself.

*Applies to: ONTAP 9.20.1 · Older releases where a line says so*
</div>

```d2
direction: down
m: "Mediator\nthird site"
a: "Site A\nfirst copy"
b: "Site B\nsecond copy"
a <-> b: "synchronous,\nunder 10 ms"
m -> a: "is it alive?"
m -> b: "is it alive?"
```

!!! note "What was checked"
    The facts come from NetApp's ONTAP 9 guides, read in December 2026. **Nothing was run on a real cluster.** Each section links to its source. Try everything on test clusters first.

## Before you begin

- **Access:** a cluster administrator on both clusters
- **Changes:** a planned failover changes which site is first. The servers need working paths to **both** sites
- **Names:** the examples use the consistency groups `cg_src` and `cg_dst`. Use your own names

Before ONTAP 9.15.1, it was called **SnapMirror Business Continuity (SM-BC)**.

## What You Protect

| | SAN: LUNs and NVMe | NAS: file shares |
|---|---|---|
| **From** | ONTAP 9.9.1 | ONTAP 9.19.1 |
| **You protect** | A **consistency group**: the volumes of one application | A full **SVM** |
| **Second site** | Works at the same time, if you choose that | **Stopped** until a failover |
| **Clusters** | AFF, ASA, or ASA r2 | AFF with 2 nodes, or AFX with up to 4 |

**A consistency group must be complete.** Put the data **and** the logs of a database in the same group. If the logs are missing, the copy can't be used.

Source: [Overview](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/index.html), [Requirements](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/prerequisites-reference.html)

## One Active Site or Two?

| Policy | How it works | Choose it for |
|---|---|---|
| **AutomatedFailOver** | One site does the work. The other passes requests on | File shares, and normal servers |
| **AutomatedFailOverDuplex** | Both sites work locally. From 9.15.1 | VMware metro clusters, Oracle RAC, SQL failover clusters |

**NVMe** works only with *Duplex*, and only with 2-node clusters.

Source: [Architecture](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/architecture-concept.html), [Set up for SAN](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/protect-task.html)

## Requirements

- [ ] The round trip between the sites takes **less than 10 ms**
- [ ] Both clusters are the same kind. AFF with ASA doesn't work, and neither does ASA with ASA r2
- [ ] Same number of nodes: 2 with 2, or 4 with 4. Four nodes need 9.16.1, or 9.18.1 on ASA r2
- [ ] The licenses *SnapMirror* and *SnapMirror synchronous* are on both clusters
- [ ] The cluster peering uses the **default IPspace**
- [ ] A Mediator runs at a **third** place

**Not possible:** MetroCluster, a cascade, volumes with the tiering policy *All*. For NAS also: FlexGroup, FlexCache, SnapLock, S3, and LUNs in the same SVM.

Source: [Requirements](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/prerequisites-reference.html), [What works together](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/interoperability-reference.html), [NAS](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/protect-nas-task.html)

## The Mediator

The two sites can't know whether the other one is down, or only the line between them. The Mediator is the third vote.

| | ONTAP Mediator | ONTAP Cloud Mediator |
|---|---|---|
| **Where** | A Linux server that you run | A NetApp cloud service, from 9.17.1 |
| **Network** | TCP 31784 from both clusters | HTTPS to `api.bluexp.netapp.com`. Under 200 ms is recommended |

You can't use both at once.

!!! danger "Without the Mediator, there's no failover"
    The data is still copied, so everything looks fine. But if a site fails now, **nothing takes over**. Watch the Mediator like the storage itself, and never put it at site A or B.

Source: [Mediator](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/mediator-install-task.html), [Cloud Mediator](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/cloud-mediator-requirements-concept.html)

## Limits

| | Limit |
|---|---|
| Consistency groups in a 2-node cluster | 50 |
| Consistency groups in a 4-node cluster | 100 |
| Volumes in a group | 80, from 9.15.1 |
| Volumes for each HA pair (AFF, ASA) | 600 in 9.20.1. Before: 400 |
| NAS SVMs for each HA pair | 50 |

Synchronous SnapMirror volumes count too. ASA r2 has its own limits. Source: [Limits](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/limits-reference.html)

## Set It Up (SAN)

**In System Manager,** on the first cluster: make a group under **Storage > Consistency groups**, then set up its protection. The guide has the steps for your release.

**On the command line,** on the **destination** cluster. The destination volumes must exist, with type `DP`:

```bash
snapmirror create -source-path svm1:/cg/cg_src -destination-path svm1_dr:/cg/cg_dst -cg-item-mappings vol1:@vol1_dr,vol2:@vol2_dr -policy AutomatedFailOverDuplex
snapmirror initialize -destination-path svm1_dr:/cg/cg_dst
snapmirror show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/protect-task.html
```

Wait for the status **InSync**. Then map the LUNs on both clusters, and look for new paths on each server. The next steps depend on your servers, so follow the guide.

For **NAS**, protect the SVM: **Cluster > Storage VMs**, menu, **Protect**, with the policy *AutomatedFailOver*.

Source: [SAN](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/protect-task.html), [NAS](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/protect-nas-task.html)

## Planned Failover

Use it before maintenance, and as a test. **First check:**

- [ ] The relationship is *InSync*
- [ ] The Mediator is connected, and has quorum
- [ ] No volume move, and no storage failover is running

Then, on the **destination** cluster:

```bash
snapmirror mediator show
snapmirror failover start -destination-path svm1_dr:/cg/cg_dst
snapmirror failover show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/planned-failover-task.html
```

Source: [Planned failover](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/planned-failover-task.html)

## After an Automatic Failover

1. **Leave it running.** The second site works now
2. Look for the reason: `snapmirror failover show -instance`
3. **Rescan the paths** on the servers
4. When the first site is back, ONTAP protects it by itself, in the other direction
5. Wait for **InSync**. Only then go back, with a planned failover

**Do you have a third, asynchronous copy?**

- **SAN, from 9.15.1:** ONTAP connects it to the new first site at the next scheduled update
- **NAS, or older releases:** it stops. You must connect it again yourself

Source: [After a failover](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/recover-unplanned-failover-task.html), [Fan-out](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/interoperability-reference.html)

## Changes Later

- **Add a volume:** from 9.13.1 without a break. Not with NVMe
- **Remove a volume:** you must delete the relationship first. **You aren't protected in this time**
- **Upgrade ONTAP:** use the automated upgrade. Check *InSync* and the Mediator before and after
- `snapmirror quiesce` and `snapmirror resume` aren't supported here

Source: [Add or remove volumes](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/add-remove-consistency-group-task.html), [Upgrade](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/upgrade-revert-task.html)

## Verify

Each day, on **both** clusters:

```bash
snapmirror mediator show
snapmirror show -expand
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/monitor-task.html
```

- [ ] The Mediator says **connected**, and quorum is **true**
- [ ] Each relationship is **InSync** and healthy
- [ ] Each server sees paths to both sites

!!! warning "It isn't a backup"
    A deleted file or an encrypted disk is copied at once. Keep a vault with old versions too. See [Policies and Layouts](../architecture/policies-and-topologies.md).

## See also

- [Health Checks](health-checks.md)
- [Ports](../architecture/ports.md#active-sync-ports)
- [Storage VM Recovery](svm-dr.md)
