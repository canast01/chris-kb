---
tags:
  - troubleshooting
  - storage
  - known-issues
description: "Find the known-issues page for your storage product, and check whether a fault is really a known bug before you act."
---
# Storage — Known Issues

<div class="kb-summary">
Find the known issues for your storage product, and check that your fault really matches before you try a fix.

*Applies to: Dell, NetApp, Everpure (Pure Storage) and Ceph. Each page lists its own versions*
</div>

## Before you begin

**These pages aren't full bug lists.** They cover the versions named at the top of each page. Vendors find new bugs all the time, and often show the fix only after you sign in. **If a bug isn't here, that doesn't mean you're safe.**

## Is It a Known Bug?

```d2
direction: down
a: "Save the exact error,\ntime and version"
b: "Is data at risk, or are\nmany systems down?" {shape: diamond}
c: "Call the vendor now"
d: "Look on the product's page,\nthen in the vendor's release notes"
e: "Same error AND\nsame version?" {shape: diamond}
f: "Read the vendor's article.\nPlan its fix"
g: "Not proven. Troubleshoot,\nor open a case"
a -> b
b -> c: "yes"
b -> d: "no"
d -> e
e -> f: "yes"
e -> g: "no, or not sure"
```

1. Write down the **exact** error, the time, and the version of the array, host and plug-in.
2. Find the product below, and compare.
3. Check the vendor's release notes for **your** version. A fix in one version may not be in another.
4. Before you update, read the known issues of the **new** version too.

**Don't try a fix because the error looks similar.** The wrong fix can cause a new problem.

## Dell

| Product | Known issues |
|---|---|
| PowerStore | [PowerStore](../products/dell/powerstore/troubleshooting/known-issues.md) |
| PowerMax | [PowerMax](../products/dell/powermax/troubleshooting/known-issues.md) |
| SRDF/S (synchronous copy) | [SRDF/S](../products/dell/srdf-s/troubleshooting/known-issues.md) |
| SRDF/A (asynchronous copy) | [SRDF/A](../products/dell/srdf-a/troubleshooting/known-issues.md) |
| PowerScale | [PowerScale](../products/dell/powerscale/troubleshooting/known-issues.md) |
| InsightIQ, for PowerScale | [InsightIQ](../products/netapp/insightiq/troubleshooting/known-issues.md) |
| Superna Eyeglass, for PowerScale | [Superna Eyeglass](../products/netapp/superna-eyeglass/troubleshooting/known-issues.md) |
| Unity | [Unity](../products/dell/unity/troubleshooting/known-issues.md) |
| VPLEX | [VPLEX](../products/dell/vplex/troubleshooting/known-issues.md) |
| RecoverPoint | [RecoverPoint](../products/dell/recoverpoint/troubleshooting/known-issues.md) |
| PowerPath | [PowerPath](../products/dell/powerpath/troubleshooting/known-issues.md) |
| Data Domain | [Data Domain](../products/dell/data-domain/troubleshooting/known-issues.md) |
| ECS / ObjectScale | [ECS and ObjectScale](../products/dell/ecs/troubleshooting/known-issues.md) |
| Dell AIOps (was CloudIQ) | [Dell AIOps](../products/dell/dell-aiops/troubleshooting/known-issues.md) |
| APEX storage | [APEX](../products/dell/apex-storage-as-a-service/troubleshooting/known-issues.md) |

## NetApp

| Product | Known issues |
|---|---|
| ONTAP | [ONTAP](../products/netapp/ontap/troubleshooting/known-issues.md) |
| SnapMirror | [SnapMirror](../products/netapp/snapmirror/troubleshooting/known-issues.md) |
| SnapCenter | [SnapCenter](../products/netapp/snapcenter/troubleshooting/known-issues.md) |
| Keystone | [Keystone](../products/netapp/keystone/troubleshooting/known-issues.md) |

## Everpure (formerly Pure Storage)

| Product | Known issues |
|---|---|
| FlashArray | [FlashArray](../products/pure/flasharray/troubleshooting/known-issues.md) |
| FlashBlade | [FlashBlade](../products/pure/flashblade/troubleshooting/known-issues.md) |
| Pure1 | [Pure1](../products/pure/pure1/troubleshooting/known-issues.md) |
| Evergreen | [Evergreen](../products/pure/evergreen/troubleshooting/known-issues.md) |
| Evergreen//One | [Evergreen//One](../products/pure/evergreen-one/troubleshooting/known-issues.md) |

## Ceph

| Product | Known issues |
|---|---|
| Ceph | [Ceph](../products/ceph/troubleshooting/known-issues.md) |

## The Problem May Not Be the Array

| Where | Known issues |
|---|---|
| Brocade switches | [Fabric OS](../../san/brocade/fabric-os/troubleshooting/known-issues.md) |
| Cisco switches | [Cisco MDS](../../san/cisco/mds/troubleshooting/known-issues.md) |
| VMware | [VMware](../../virtualization/vmware/operations/troubleshooting/known-issues.md) |
| Veeam | [Veeam](../../backup/products/veeam/troubleshooting/known-issues.md) |

## What to Give the Vendor

- The serial number and version, and your contract number
- The exact error, and when it started, with the time zone
- What changed just before it
- How many systems and users have the problem
- The logs that the vendor asks for. **Check them for passwords first**

## See also

- [Storage Troubleshooting](index.md)
- [Storage Latency](storage-latency/index.md)
- [Replication Failures](replication-failures/index.md)
- [Storage Runbooks](../runbooks/index.md)
