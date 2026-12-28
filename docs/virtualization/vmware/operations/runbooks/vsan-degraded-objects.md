---
tags:
  - operations
  - vsan
description: "What to do when vSAN objects are absent, degraded or not compliant."
---
# vSAN Degraded Objects Runbook

<div class="kb-summary">
vSAN has lost a copy of some data. Find the cause, let it rebuild, and don't make it worse.

*Applies to: vSAN 8.0, checked against the 8.0 manual*
</div>

| State | Meaning | What vSAN does |
|---|---|---|
| **Degraded** | A disk or controller has failed for good | Rebuilds **immediately** |
| **Absent** | A host, disk or network link is gone, and may come back | Waits **60 minutes** by default, then rebuilds |
| **Noncompliant** | Fewer copies than the storage policy wants | The VM still works if the object is *healthy* |
| **Unhealthy / inaccessible** | Not enough copies or votes left | **The VM can't use this data.** Treat it as an incident |

```d2
direction: down

a: "vSAN alarm"
b: "Any object\ninaccessible?" {shape: diamond}
s: "Support case now.\nChange nothing"
c: "Host, disk or\nnetwork problem?" {shape: diamond}
h: "Bring the host back\nwithin 60 minutes if you can"
d: "Replace the disk\nafter the rebuild"
n: "Fix the vSAN network"
r: "Wait for the resync"
o: "All objects healthy"

a -> b
b -> s: yes
b -> c: no
c -> h: host
c -> d: disk
c -> n: network
h -> r
d -> r
n -> r
r -> o
```

## Before you begin

- **Access:** vCenter, and SSH to one vSAN host
- **Check for work in progress.** Is a host in maintenance mode? Then absent objects are expected

!!! danger "While objects aren't healthy, don't"
    - put another host into maintenance mode, or reboot one
    - remove a disk or a disk group
    - delete VMs or files that you find on the datastore
    - change the storage policy to make the alarm go away

    Each of these can turn a warning into lost data.

## Step 1: How bad is it?

1. **Cluster → Monitor → vSAN → Skyline Health**
2. **Cluster → Monitor → vSAN → Virtual Objects**. Select an object, then **View Placement Details** to see the host and disk.

Or on a host ([ESXCLI vSAN reference](https://developer.broadcom.com/xapis/esxcli-command-reference/9.0.0/namespace/esxcli_vsan.html)):

```bash
esxcli vsan debug object health summary get
esxcli vsan cluster get
esxcli vsan health cluster list
```

If the summary shows inaccessible objects, stop and open a support case.

## Step 2: Find the cause

- [ ] **Host:** is one disconnected or in maintenance mode?
- [ ] **Disk:** **Configure → vSAN → Disk Management**, and the hardware log
- [ ] **Network:** does `esxcli vsan cluster get` show the same number of members on **every** host? If not, the cluster is split

## Step 3: Watch the rebuild

**Monitor → vSAN → Resyncing Objects**, or:

```bash
esxcli vsan debug resync summary get
```

If nothing moves, check two things. Is there enough [free capacity](vsan-capacity-check.md)? Are there enough hosts for the storage policy? A policy that needs three hosts can't be met with two.

## Step 4: Repair

- **Disk:** [replace a failed capacity disk](../../products/vsan/operations/procedures.md#replace-a-failed-capacity-disk)
- **Host:** [ESXi Host Failure](host-failure.md)
- **Still degraded after the rebuild time:** collect logs, and open a case

## Verify

- [ ] All objects are healthy and compliant
- [ ] Nothing is resyncing
- [ ] Skyline Health has no red results. Select **Retest**
- [ ] Capacity is still below the thresholds

Source: "Handling Failures and Troubleshooting vSAN" in the [vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf).

## See also

- [vSAN Capacity Review](vsan-capacity-check.md)
- [Scenario: vSAN disk failure](../../topics/scenarios/vsan-disk-component-failure.md)
- [vSAN troubleshooting](../../products/vsan/troubleshooting/index.md)
