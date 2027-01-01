---
tags:
  - operations
  - esxi
  - vmware
description: "Update or upgrade ESXi hosts with an image: checks, steps, vSAN, and how to go back."
---
# ESXi — Install & Upgrade

<div class="kb-summary">
Update or upgrade ESXi hosts one by one, without downtime for the virtual machines.

*Applies to: ESX 9.x (VCF/VVF 9) and ESXi 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

c: "Check versions\nand hardware"
v: "vCenter is done"
o: "One test host"
h: "The other hosts,\none at a time"
k: "Check"
c -> v -> o -> h -> k
```

## Before you begin

- **Access:** *Administrator* on the cluster
- **vCenter first:** it must have the same version or a newer one
- **Space:** can the cluster run without one host?
- **DRS:** fully automated. Otherwise you have to move the virtual machines by hand
- **vSAN:** everything is green, and no resync is running
- **Way back:** [save the settings of each host](backup-restore.md)

## Check the Hardware

1. Look up the server, network cards and storage cards in the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/), for the **new** version.
2. Update the firmware as the server maker says. Driver and firmware must fit together.
3. **Going to 9.x?** Some older cards no longer work at all. The host then loses its network or storage. Check your cards against [KB 391170](https://knowledge.broadcom.com/external/article/391170) first.
4. Is the target really newer? A late patch of 8.0 can be newer than an early 9.0. For example, 8.0 U3i to 9.0.2.0 isn't supported: [KB 457561](https://knowledge.broadcom.com/external/article/457561).

## Update a Cluster

ESXi 9.x only works with **images**. Baselines are gone ([KB 379388](https://knowledge.broadcom.com/external/article/379388)). On 8.0, change the cluster to an image now: *cluster → Updates → Image*.

1. Open *cluster → Updates → Image*, and choose *Edit*.
2. Choose the ESXi version, the add-on of your server maker, and drivers if you need them.
3. Choose *Validate*, then *Save*.
4. *Check compliance* shows what will change on each host.
5. *Run pre-check*, and fix what it finds.
6. **Remediate a single host first.** Watch it for a day.
7. Then choose *Remediate all*. It takes one host at a time.

For each host, Lifecycle Manager moves the virtual machines away, installs the image, restarts, and brings the host back.

!!! warning "What stops it"
    A host can't be emptied if a virtual machine can't move: a connected ISO, a device passed through, a local disk, or a rule that leaves it no other host.

## With vSAN

- Lifecycle Manager waits for the health check between the hosts. Don't push it
- *Ensure accessibility* is the normal choice. For a longer absence, use *Full data migration*
- After all hosts are done, you can upgrade the disk format. **There's no way back from that,** so wait a few weeks

## Go Back

ESXi keeps the version from before the last change on its start disk. So you can go back, also from 9.0 to 8.0:

1. Put the host into maintenance mode, and restart it.
2. When the bar appears at the start, press **Shift+R**, several times if needed.
3. Check the build number, and press **Y**, then **Enter**.

This is [KB 316592](https://knowledge.broadcom.com/external/article/316592). It only works **once**, and only if nothing else was installed after the update. With an image, set the cluster back to the old image too. Otherwise the host shows as not compliant.

If that doesn't work: install the old version, and [bring back the settings](backup-restore.md).

## Verify

- [ ] `esxcli system version get` shows the new build
- [ ] The host is connected, without new alarms
- [ ] All paths to the storage are there: `esxcli storage core path list`
- [ ] All network cards are up: `esxcli network nic list`
- [ ] vSAN is green, and no resync is running
- [ ] A test machine can move to the host and back
- [ ] The cluster is compliant

## See also

- [ESXi — Backup & Restore](backup-restore.md)
- [ESXi — Known Issues](../troubleshooting/known-issues.md)
- [vCenter — Install & Upgrade](../../vcenter/operations/install-upgrade.md)
