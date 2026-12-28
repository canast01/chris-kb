---
tags:
  - scenarios
  - vmware
description: "VMs stopped or became inaccessible: find out whether vSphere HA restarted them, why some did not start, and what to do next."
---
# VM Inaccessible / HA Failover

<div class="kb-summary">
VMs stopped or became inaccessible. Find out what HA did, then help the VMs that it couldn't restart.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**Look before you act.** HA may already be restarting the VMs.

```d2
direction: down

a: "HA lost contact\nwith a host"
b: "Does the host still write\nto its heartbeat datastore?" {shape: diamond}
c: "Host failed"
d: "Host lives, but its\nnetwork is cut off"
e: "HA restarts its VMs\non other hosts"
f: "The isolation response\ndecides: leave, shut down\nor power off"

a -> b
b -> c: no
b -> d: yes
c -> e
d -> f
f -> e: "after they\nare off"
```

On vSAN there are no heartbeat datastores, unless you have other shared storage too.

## Step 1: What happened?

| You see | Meaning |
|---|---|
| The host is *Not responding*, its VMs don't answer | The host failed |
| The host is *Not responding*, its VMs **answer** | Only management is lost: [host disconnected](esxi-host-disconnected.md) |
| VMs show *inaccessible*, hosts are fine | The storage is gone: [datastore inaccessible](storage-apd-datastore-inaccessible.md) |
| One VM stopped, everything else is fine | A problem of this VM. Read its events |

## Step 2: What did HA do?

Select the cluster, then **Monitor → Tasks and Events → Events**. Show the cluster entries, and search for `vSphere HA` ([KB 316525](https://knowledge.broadcom.com/external/article/316525)):

- *vSphere HA initiated a failover action*: it has started
- *vSphere HA restarted virtual machine … on host …*: this one is done

With PowerCLI:

```powershell
Get-VIEvent -Entity (Get-Cluster '<cluster>') -Start (Get-Date).AddHours(-4) -MaxSamples 5000 |
  Where-Object FullFormattedMessage -match 'vSphere HA' |
  Sort-Object CreatedTime | Select-Object CreatedTime, FullFormattedMessage
```

## Step 3: Why didn't a VM start?

HA only restarts VMs that were **on** before the failure.

| Reason | Check |
|---|---|
| Restart priority is *Disabled* | **Cluster → Configure → VM Overrides** |
| Not enough unreserved capacity | [HA admission control breach](ha-admission-control-breach.md) |
| No other host can reach its files | Datastore on the other hosts |
| No compatible host | Rules, CPU type, network that exists on one host only |
| The host was **disconnected** by hand | Its VMs aren't protected |
| It waits for another VM | Restart rules between VM groups |

When the cause is gone, HA tries again by itself.

## Step 4: Start a VM by hand

1. Check that the old host is **really off**, or that the VM isn't running there. Use the remote console.
2. Check that HA isn't restarting it at this moment.
3. Power it on.

!!! danger "The VM file is locked?"
    Then it is still running somewhere, or a host still holds it. **Find that host first.** Don't copy, re-register or force it.

## Step 5: vSAN

Data that was on the failed host now has fewer copies. vSAN waits 60 minutes, then rebuilds it. **Don't put another host into maintenance mode.** See [vSAN Degraded Objects](../../operations/runbooks/vsan-degraded-objects.md).

## Verify

- [ ] Every VM that ran before runs again
- [ ] The owners tested their applications. A running VM isn't proof
- [ ] HA is on, and shows no errors on any host
- [ ] The rest of the cluster could handle one more failure
- [ ] vSAN has no unhealthy objects
- [ ] The failed host is repaired, or in maintenance mode

## See also

- [ESXi Host Failure Runbook](../../operations/runbooks/host-failure.md)
- [HA admission control](../ha-admission-control/index.md)
- [Scenarios](index.md)
