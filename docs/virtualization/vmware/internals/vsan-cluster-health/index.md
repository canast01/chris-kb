---
tags:
  - internals
  - vmware
  - vsan
  - vsphere-8
description: "vSAN tracks health for each component. An absent component gets 60 minutes to come back before vSAN rebuilds it. A degraded one is rebuilt at once."
---
# vSAN Cluster Health

<div class="kb-summary">
vSAN tracks health for each component. An **absent** component might come back, so vSAN waits 60 minutes before rebuilding it. A **degraded** component has failed for good, so vSAN rebuilds it at once. This page also covers rebuilds, resync limits, rebalancing and health checks.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

a: "Active" {shape: rectangle}
q: "What did\nvSAN detect?" {shape: diamond}
b: "Absent\nmight come back" {shape: rectangle}
e: "Degraded\npermanent failure" {shape: rectangle}
t: "Back within\n60 minutes?" {shape: diamond}
r: "Rebuild on\nother hosts or disks" {shape: rectangle}
c: "Copy the changes it missed" {shape: rectangle}

a -> q: "component lost"
q -> b: "host or network down"
q -> e: "device failed"
b -> t
t -> c: "Yes"
t -> r: "No"
e -> r: "starts at once"
c -> a
r -> a
```

## Health Checks Taxonomy

vSAN Health Service categorizes checks across five domains, under **Monitor → vSAN → Skyline Health** on the cluster:

| Domain | Example checks | Action on failure |
|--------|---------------|-------------------|
| Hardware compatibility | HCL compliance, driver version, firmware version | Update driver/firmware or replace hardware |
| Network | MTU consistency, connectivity between hosts, vmknic configuration | Fix the MTU mismatch or the network path |
| Data | Object health, component health, resync status | Rebuild degraded objects, expand capacity |
| Performance | Latency, throughput, IOPS per disk group | Identify hot disks, rebalance, add capacity |
| Limits | Host count, disk count, object count vs. maximums | Scale out or redistribute objects |

You can also run the health test from PowerCLI with [Test-VsanClusterHealth](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.storage/commands/test-vsanclusterhealth):

```powershell
# Run the test now
Test-VsanClusterHealth -Cluster (Get-Cluster "<cluster-name>")

# Show the result of the last test instead
Test-VsanClusterHealth -Cluster (Get-Cluster "<cluster-name>") -UseCache
```

## Component State Machine

Each vSAN object (VMDK, swap, namespace) is decomposed into **components** distributed across disk groups according to the storage policy (e.g., FTT=1 with RAID-1 = 2 data components + 1 witness).

| State | Meaning | Object accessibility |
|-------|---------|---------------------|
| ACTIVE | Component on-disk and accessible | Object fully accessible if quorum met |
| ABSENT | Component host or disk temporarily offline | Object accessible if quorum met; watch timer |
| DEGRADED | Permanent failure, such as a failed device; the rebuild starts at once, with no 60-minute wait | Object accessible but not fully protected |
| REBUILDING | New component being written on alternate disk group | Object accessible; protection restoring |
| STALE | Component is back but missed some changes | Doesn't count until vSAN has brought it up to date |

**Quorum rule**: a vSAN object is accessible when more than 50% of its votes are from ACTIVE components. ABSENT components do not count. The witness component counts as 1 vote to break ties.

## Rebuild Trigger: Object Repair Timer

CLOM (Cluster Level Object Manager) rebuilds **absent** components after a delay, 60 minutes by default. The delay doesn't apply to **degraded** components. VMware recommends keeping the default. See [Failure States of vSAN Components](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/7-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/failure-handling-in-virtual-san/component-failure-states-in-virtual-san.html).

**To see or change the timer:** select the cluster, then **Configure → vSAN → Services → Advanced Options → Object Repair Timer**. This changes the whole cluster at once. Afterwards, **wait at least 180 seconds** before any maintenance, disk or reboot work.

To check the value on one host:

```bash
esxcli system settings advanced list -o /VSAN/ClomRepairDelay
```

```text title="What to look for"
Int Value is the current delay in minutes. The default is 60.
The value should be the same on every host in the cluster.
```

- A shorter time can start large rebuilds that weren't needed, for example while a host is only rebooting for updates.
- If you change it, set it back to 60 when the work is done.
- Changing it doesn't speed up a rebuild that's already running.
- If you need a rebuild sooner, use **Repair objects immediately** in the vSphere Client.

Sources: [Broadcom KB 327031](https://knowledge.broadcom.com/external/article/327031/changing-the-default-repair-delay-time-f.html) and [KB 445909](https://knowledge.broadcom.com/external/article/445909/reference-for-vsan-resync-wait-period-an.html).

## Resync Progress and Throttle

**Resync** is the copying vSAN does when it rebuilds, rebalances or moves data. To follow it, select the cluster, then **Monitor → vSAN → Resyncing objects**. From an ESXi host:

```bash
# Summary of what is still to be copied
esxcli vsan debug resync summary get

# Current resync speed in Mbps
esxcli vsan resync bandwidth get

# Current limit. 0 means there is no manual limit
esxcli vsan resync throttle get
```

```text title="Example output with no resync running and no limit (Broadcom KB 326955)"
# bandwidth get
Level: 0 Mbps

# throttle get
Level: 0 Mbps
```

**Leave the limit at 0 in normal use.** vSAN already balances resync against VM traffic. Set a limit only when resync is clearly slowing down VMs, because **your data has less protection until the resync finishes**.

```bash
# Limit resync to 200 Mbps for each disk group on this host (0 to 512)
esxcli vsan resync throttle set --level=200

# Remove the limit again
esxcli vsan resync throttle set --level=0
```

```text title="Check with: esxcli vsan resync throttle get"
Level: 200 Mbps     after you set the limit
Level: 0 Mbps       after you remove it
```

- The limit applies to each **disk group**, so a host with three disk groups can use three times that amount.
- vCenter can overwrite a limit set with `esxcli`. For a lasting change, Broadcom uses a [PowerCLI script](https://knowledge.broadcom.com/external/article/371138).

Sources: [Broadcom KB 445909](https://knowledge.broadcom.com/external/article/445909/reference-for-vsan-resync-wait-period-an.html), [KB 326955](https://knowledge.broadcom.com/external/article/326955/understanding-host-level-resync-manageme.html) and [KB 326963](https://knowledge.broadcom.com/external/article/326963/vsan-skyline-health-resync-operations.html).

## Object Health Inspection

Start with the summary. It counts the objects in each health state for the whole cluster:

```bash
esxcli vsan debug object health summary get
```

```text title="Example output (from Broadcom's guide)"
Health Status                                     Number Of Objects
------------------------------------------------  -----------------
reduced-availability-with-no-rebuild-delay-timer                  0
reduced-availability-with-active-rebuild                          0
inaccessible                                                      0
data-move                                                         0
healthy                                                           1
nonavailability-related-incompliance                              0
nonavailability-related-reconfig                                  0
reduced-availability-with-no-rebuild                              0
```

**If `inaccessible` is above 0, act at once.** Those objects can't be read. Don't remove disks, delete objects or reboot hosts; contact Broadcom support.

To look at single objects:

```bash
# Shows 100 objects at most by default
esxcli vsan debug object list

# One object
esxcli vsan debug object list -u <object-uuid>
```

```powershell
# PowerCLI: objects that aren't healthy
Get-VsanObject -Cluster (Get-Cluster "<cluster-name>") | Where-Object { $_.VsanHealth -ne "healthy" }
```

Sources: [Using Esxcli Commands with vSAN](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/using-esxcli-commands-with-vsan.html) and the [ESXCLI reference](https://developer.broadcom.com/xapis/esxcli-command-reference/latest/namespace/esxcli_vsan.html).

## Disk Group and Storage Pool Health

**vSAN Original Storage Architecture (OSA)** uses disk groups: one cache device plus one or more capacity devices.

| Failure | What it affects | What vSAN does |
|---------|-----------------|----------------|
| Cache device | The **whole disk group** | Marks the components degraded and rebuilds them elsewhere at once |
| Capacity device, deduplication off | The components on that device | Marks them degraded and rebuilds them elsewhere at once |
| Capacity device, deduplication on | The **whole disk group** | Same as a cache device failure |
| Host | Every component on that host | Marks them absent and waits for the Object Repair Timer (60 minutes) |

- vSAN can only rebuild if the storage policy keeps a second copy and there's enough free space on other hosts.
- **You can't swap a cache device by itself.** Remove the whole disk group, replace the device, and create the group again. Run the pre-check first.

**vSAN Express Storage Architecture (ESA)** has no disk groups or separate cache devices. Each host has one storage pool, and you can replace a single device.

Sources: [flash caching device failure](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/failure-handling-in-virtual-san/a-flash-caching-device-is-not-accessible.html), [replacing a caching device](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/7-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/replacing-existing-hardware-components-in-vsan-cluster/replace-a-flash-caching-device-in-vsan-cluster.html) and [Broadcom KB 315532](https://knowledge.broadcom.com/external/article/315532/managing-and-configuring-a-vsan-disk-gro.html).

## Rebalancing

vSAN moves data between devices in two situations:

| Type | Starts when | Can you change it? |
|------|-------------|--------------------|
| Reactive | A capacity device is 80% full or more | No. It's always on, but it doesn't run if every device is over 80% |
| Automatic (proactive) | Two devices differ by 30% or more in how full they are | Yes. You can turn it on or off and change the 30% |

To change automatic rebalance: select the cluster, then **Configure → vSAN → Services → Advanced Options → Automatic Rebalance**. Rebalancing can slow down VMs while it runs. It stops when the difference is down to half the threshold, 15% by default.

**There's no `esxcli` command to start or stop a rebalance.**

If every device is over 80% full, rebalancing can't help. Add capacity or free up space.

Sources: [Broadcom KB 319926](https://knowledge.broadcom.com/external/article/319926/vsan-proactive-rebalance-and-automatic-r.html) and [Configure Automatic Rebalance](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/monitor-the-vsan-cluster/about-vsan-cluster-rebalancing/configure-automatic-rebalance-in-vsan-cluster.html).

## vSAN Health Check Procedure

**1. In the vSphere Client**

1. Select the cluster, then open the vSAN health page under **Monitor → vSAN**.
2. Run the test again so you don't read old results.
3. Open every red or yellow item and read its advice.
4. Look at **Resyncing objects** for rebuilds that are still running.

**2. With PowerCLI**

```powershell
Connect-VIServer -Server <vcenter-name>
Test-VsanClusterHealth -Cluster (Get-Cluster "<cluster-name>")
```

**3. From an ESXi host** (useful when vCenter is down)

```bash
# All health checks
esxcli vsan health cluster list

# Details of one check, using its name from the list
esxcli vsan health cluster get -t "<test name>"

# Cluster membership: every host should list the same members
esxcli vsan cluster get

# Disks that vSAN uses on this host (OSA), or the storage pool (ESA)
esxcli vsan storage list
esxcli vsan storagepool list
```

```text title="What to look for"
health cluster list:  no test shows red
cluster get:          the same member count on every host
storage list:         every disk you expect is listed
```

**Pass:** no red checks, no `inaccessible` objects, and every host in the same cluster. **If hosts show different members, the network is partitioned.** Fix the network before you do any disk or host work.

## Common Health Check Failures

| Health check | Usual cause | What to do |
|--------------|-------------|------------|
| MTU check failed | Different MTU sizes on the path | Use the same MTU on every vSAN adapter, virtual switch and physical switch port |
| Hardware compatibility database out of date | vCenter can't reach the internet | Download `all.json` on another computer, then use **Update From File** on the health page ([KB 315556](https://knowledge.broadcom.com/external/article/315556/updating-the-vsan-hcl-database-manually.html)) |
| Disk format can be upgraded | Hosts were upgraded but the disk format wasn't | Clear all vSAN alerts and run the upgrade pre-check first. **You can't go back afterwards, and some older hosts can't join** ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/upgrading-the-vsan-cluster/about-the-virtual-san-disk-format.html)) |
| Close to the component limit | Too many objects | Remove snapshots you no longer need, or add hosts |
| Resync operations throttled | A manual resync limit was left on | Set it back to 0 when VMs no longer need protecting |

