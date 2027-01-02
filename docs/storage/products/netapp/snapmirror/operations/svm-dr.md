---
tags:
  - netapp
  - operations
description: "Copy a full NetApp storage VM with SnapMirror: what is copied, what is not, setup, failover and the way back, with the commands in the right order."
---
# SnapMirror — Storage VM Recovery

<div class="kb-summary">
Copy a full storage VM with its shares and settings, switch to the copy, and go back.

*Applies to: ONTAP 9.20.1 · Older releases where a line says so*
</div>

```d2
direction: down
a: "svm1\nclients work here"
b: "svm1_dr\nstopped"
a -> b: "1. data and settings"
b -> a: "2. after a failover:\nthe way back" {style.stroke-dash: 4}
```

!!! note "What was checked"
    The facts come from NetApp's ONTAP 9 guides, read in December 2026. **Nothing was run on a real cluster.** Each section links to its source. Try everything on test clusters first.

## Before you begin

- **Access:** a cluster administrator on **both** clusters
- **Changes:** a failover stops the clients for some time. **Never run both storage VMs at once** if you use `-identity-preserve true`, because both can have the same addresses
- **ONTAP version:** both clusters need the **same release**, or a failover and the way back aren't supported
- **Names:** the examples use `svm1` for the source and `svm1_dr` for the copy. Use your own names

A storage VM is also called an **SVM** or *vserver*. This is for file shares and block storage on one SVM. For one volume, use the [normal failover](procedures.md#failover-procedure).

## What Is Copied

It depends on two settings:

| | Setting 1: everything | Setting 2: without the network | Setting 3: the basics |
|---|---|---|---|
| **`-identity-preserve`** | `true` | `true` | `false` |
| **Policy with `-discard-configs network`** | No | Yes | |
| Network interfaces for NAS | Yes | **No** | **No** |
| Routes | Yes | **No** | **No** |
| SMB server, export policies | Yes | Yes | **No** |
| DNS, LDAP | Yes | Yes | **No** |
| SMB shares, local users | Yes | Yes | Yes |
| Volumes, snapshots, quotas | Yes | Yes | Yes |

- **Same network on both sites:** setting 1
- **Different networks:** setting 2. You make the interfaces on the copy yourself
- **Setting 3:** you do most of the work yourself in a disaster

!!! danger "These are never copied"
    - **SAN:** iSCSI and FC settings, SAN interfaces, igroups, port sets, and **LUN serial numbers**. The LUNs are there, but no server can see them until you map them again
    - **Files, qtrees and quotas in the root volume** of the SVM. Don't keep data there

Source: [What is copied](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-svm-replication-concept.html)

## What Doesn't Work

- Copies inside the same cluster
- SVMs with ONTAP S3
- Together with SnapMirror synchronous or SnapMirror Cloud
- **IPsec** on this SVM, from ONTAP 9.19.1

**NetApp's recommended limits:** 300 FlexVol volumes for each SVM, 1,000 for each HA pair, and 128 relationships for each cluster. Your model can have lower ones.

Source: [Support details](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-svm-replication-concept.html), [IPsec](https://docs.netapp.com/us-en/ontap/data-protection/replicate-entire-svm-config-task.html)

## Set It Up

First connect the clusters: [peering](../deploy/index.md#configure-cluster-peering).

1. **Destination cluster:** make an empty SVM for the copy

    ```bash
    vserver create -vserver svm1_dr -subtype dp-destination
    ```

2. Connect the two SVMs: [SVM peering](../deploy/index.md#configure-svm-peering)
3. **Only for different networks:** make a policy without the network settings. Make the same one on the source cluster, for the way back

    ```bash
    snapmirror policy create -vserver svm1_dr -policy DR_no_network -type async-mirror -discard-configs network
    ```

4. **Destination cluster:** make the schedule and the relationship. **The colon after the name is important**

    ```bash
    job schedule cron create -name every_30_min -minute 0,30
    snapmirror create -source-path svm1: -destination-path svm1_dr: -type XDP -schedule every_30_min -policy MirrorAllSnapshots -identity-preserve true
    vserver stop -vserver svm1_dr
    snapmirror initialize -source-path svm1: -destination-path svm1_dr:
    ```

Official help: [NetApp, replicate entire svm config](https://docs.netapp.com/us-en/ontap/data-protection/replicate-entire-svm-config-task.html).

**The shortest schedule** is 15 minutes for FlexVol volumes, and 30 minutes for FlexGroup volumes.

Source: [Copy an SVM](https://docs.netapp.com/us-en/ontap/data-protection/replicate-entire-svm-config-task.html), [Without the network](https://docs.netapp.com/us-en/ontap/data-protection/exclude-lifs-svm-replication-task.html)

## Leave Out a Volume

All writable volumes are copied, new ones too. To leave one out, on the **source** cluster:

```bash
volume modify -vserver svm1 -volume scratch -vserver-dr-protection unprotected
```

Official help: [NetApp, exclude volumes svm replication](https://docs.netapp.com/us-en/ontap/data-protection/exclude-volumes-svm-replication-task.html).

**Write down why.** In a disaster, this volume is gone. Source: [Leave out volumes](https://docs.netapp.com/us-en/ontap/data-protection/exclude-volumes-svm-replication-task.html)

## Failover

**Is the source really down?** If not, stop the clients first, and run one last update.

1. **Destination cluster:** stop the transfers, and make the copy writable

    ```bash
    snapmirror quiesce -source-path svm1: -destination-path svm1_dr:
    snapmirror abort -source-path svm1: -destination-path svm1_dr:
    snapmirror break -source-path svm1: -destination-path svm1_dr:
    ```

2. **Source cluster, if you can reach it:** stop the old SVM. **You must do this before step 3** with `-identity-preserve true`

    ```bash
    vserver stop -vserver svm1
    ```

3. **Destination cluster:** start the copy

    ```bash
    vserver start -vserver svm1_dr
    ```

4. Make what wasn't copied: interfaces, igroups and LUN maps. Then change DNS, if needed
5. Test with one client before you tell everyone

Official help: [NetApp, make svm destination volumes writeable](https://docs.netapp.com/us-en/ontap/data-protection/make-svm-destination-volumes-writeable-task.html).

!!! warning "You can't reach the old site?"
    Make sure that it can't come back by itself with the same addresses. For example, ask the network team to block it.

Source: [Make the copy writable](https://docs.netapp.com/us-en/ontap/data-protection/make-svm-destination-volumes-writeable-task.html)

## Go Back

The data on `svm1_dr` is now the newest. **A resync overwrites the target,** so read each command twice: the first name is the source of the data.

1. **Original source cluster:** copy the changes back. Use the **same** policy and the same `-identity-preserve` as before

    ```bash
    snapmirror create -source-path svm1_dr: -destination-path svm1: -policy MirrorAllSnapshots -identity-preserve true
    snapmirror resync -source-path svm1_dr: -destination-path svm1:
    snapmirror show -destination-path svm1:
    ```

2. Wait until it's finished. **Stop the applications**
3. **Original destination cluster:** stop the copy, and check that it's *stopped*

    ```bash
    vserver stop -vserver svm1_dr
    vserver show -vserver svm1_dr
    ```

4. **Original source cluster:** get the last changes. Wait after each command until it's done

    ```bash
    snapmirror update -source-path svm1_dr: -destination-path svm1:
    snapmirror quiesce -source-path svm1_dr: -destination-path svm1:
    ```

5. **Only when the status is *Quiesced*:**

    ```bash
    snapmirror break -source-path svm1_dr: -destination-path svm1:
    vserver start -vserver svm1
    ```

6. Test the applications. **Up to here, `svm1_dr` still has all the data**
7. **Original destination cluster:** protect the source again

    ```bash
    snapmirror resync -source-path svm1: -destination-path svm1_dr:
    ```

8. Delete the relationship for the way back, as in NetApp's last two steps

Official help: [NetApp, reactivate original source svm](https://docs.netapp.com/us-en/ontap/data-protection/reactivate-original-source-svm-task.html).

**The resync fails?** Then the two sides have no common snapshot. You need a full transfer with `snapmirror initialize`. Plan the time.

Source: [Go back to the source](https://docs.netapp.com/us-en/ontap/data-protection/reactivate-original-source-svm-task.html)

## Verify

- [ ] `snapmirror show` lists the SVM with a colon, and it's healthy
- [ ] `svm1_dr` is **stopped** in normal times
- [ ] A list of the things that aren't copied is on paper: interfaces, igroups, LUN maps
- [ ] You did one full test, there and back, this year

## See also

- [Procedures](procedures.md)
- [Policies and Layouts](../architecture/policies-and-topologies.md)
- [Active Sync](active-sync.md)
