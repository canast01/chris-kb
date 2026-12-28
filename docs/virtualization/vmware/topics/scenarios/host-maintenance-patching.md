---
tags:
  - scenarios
  - vmware
description: "Patch the hosts of a cluster one after the other without stopping VMs, with vSphere Lifecycle Manager or by command line."
---
# Host Maintenance and Patching

<div class="kb-summary">
Patch all hosts of a cluster, one after the other, without stopping VMs.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

Let **vSphere Lifecycle Manager** do the work. It empties each host, patches it, restarts it and takes it back.

```d2
direction: down

a: "Cluster healthy?"
b: "Pre-check"
c: "Empty the host:\nmaintenance mode"
d: "Patch and restart"
e: "Host back,\nchecks good"
f: "vSAN: wait until\nresync is finished"
g: "Next host"

a -> b
b -> c
c -> d
d -> e
e -> f
f -> g
g -> c: "one at a time"
```

## Before you begin

- [ ] Approved window: [Maintenance Window](../../operations/runbooks/maintenance-window.md)
- [ ] vCenter is at the same or a newer version than the hosts will be
- [ ] A new vCenter backup
- [ ] The rest of the cluster has room for one host less
- [ ] vMotion works, tested with one VM
- [ ] No red alarms, and vSAN isn't resyncing
- [ ] Drivers and firmware are supported with the new version
- [ ] Backup jobs are paused for the window, if they use these VMs

Not for you if you run **VxRail** or **VMware Cloud Foundation**. Use their own update process.

## Step 1: Pre-check

**Cluster → Updates**, then run the pre-check. Repair everything that it finds. Look at these by hand:

| Blocks the evacuation | Do this |
|---|---|
| Connected ISO or USB device | Disconnect it |
| VM on local storage | Move it, or plan to stop it |
| Rules that tie a VM to the host | Ask the owner |
| Too little HA capacity | Add capacity or stop VMs. More: [Host Evacuation](../../operations/runbooks/host-evacuation.md) |

## Step 2: Remediate

1. **Cluster → Updates**. Clusters with one image: **Image**. Older clusters: **Baselines**.
2. Check compliance, then select **Remediate**.
3. Start with **one** host. Check it, then do the rest.

On vSAN, *Ensure accessibility* is the default for the data. During the restart, some data has fewer copies: [the three options](../../operations/runbooks/esxi-host-maintenance.md#step-2-vsan-only-choose-what-happens-to-the-data).

## Without Lifecycle Manager

For a single host:

1. Put it into [maintenance mode](../../operations/runbooks/esxi-host-maintenance.md).
2. Copy the offline bundle (ZIP) to a datastore.
3. Find the profile name, test, then install:

    ```bash
    esxcli software sources profile list -d /vmfs/volumes/<datastore>/<bundle>.zip
    esxcli software profile update --dry-run -d /vmfs/volumes/<datastore>/<bundle>.zip -p <profile>
    esxcli software profile update -d /vmfs/volumes/<datastore>/<bundle>.zip -p <profile>
    ```

4. Restart the host, check it, then leave maintenance mode.

!!! warning "Not with `esxcli software vib update`"
    From ESXi 8.0 Update 2, this fails with *ESXi version change is not allowed*. Use `profile update` ([KB 380215](https://knowledge.broadcom.com/external/article/380215)).

## Step 3: Check each host

```bash
esxcli system version get
```

- [ ] New version and build
- [ ] The host is **Connected**, with no HA error
- [ ] All storage paths and network links are back
- [ ] vSAN: `esxcli vsan debug resync summary get` shows nothing left

**Only then start the next host.**

## If it goes wrong

| Problem | Do this |
|---|---|
| The host stays in *Entering Maintenance Mode* | [If it's stuck](../../operations/runbooks/esxi-host-maintenance.md#if-its-stuck) |
| The host doesn't come back | Remote console, then [host disconnected](esxi-host-disconnected.md) |
| Purple screen after the patch | [PSOD](psod-esxi-kernel-panic.md). Stop the rollout |
| Remediation fails on one host | Read the task error. Don't skip ahead to the others |

## Verify

- [ ] All hosts have the same build
- [ ] The cluster shows as compliant
- [ ] HA and DRS are on, as before
- [ ] vSAN health is good
- [ ] The [version list](../../reference/inventory/version-inventory.md) is updated

## See also

- [ESXi Host Maintenance Mode Runbook](../../operations/runbooks/esxi-host-maintenance.md)
- [ESXi install and upgrade](../../products/esxi/operations/install-upgrade.md)
- [Scenarios](index.md)
