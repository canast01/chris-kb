---
tags:
  - operations
  - esxi
description: "What to do when an ESXi host fails or stops responding in vCenter."
---
# ESXi Host Failure Runbook

<div class="kb-summary">
A host is down, or vCenter can't reach it. Find out which, protect the VMs, then repair it.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**"Not responding" doesn't mean that the VMs are down.** vCenter shows this when it gets no heartbeat from the host for 60 seconds. A blocked UDP port 902 is a common cause ([KB 318647](https://knowledge.broadcom.com/external/article/318647)).

```d2
direction: down

n: "vCenter: host\nNot Responding"
p: "Do its VMs answer\non the network?" {shape: diamond}
m: "Management problem.\nVMs are running"
c: "Remote console\n(iDRAC, iLO)"
u: "Host is up:\ncheck network and storage"
d: "Host crashed or is off"
h: "Check that HA restarted\nthe VMs on other hosts"
r: "Hardware or support case"

n -> p
p -> m: yes
p -> c: no
c -> u
c -> d
d -> h -> r
```

## Before you begin

- **Access:** vCenter, `root` on the host, and the server's remote console
- **Don't reboot the host** while its VMs still answer. You would stop them
- **Don't remove the host from vCenter.** Disconnecting is safe, removing deletes its history

## Step 1: What's affected?

- [ ] One host, or several? Several at once points to network, storage or power
- [ ] Which VMs were on it? See the host's **VMs** tab
- [ ] Do these VMs answer?
- [ ] Did HA restart them on other hosts? See **Cluster → Monitor → Events**

## Step 2: VMs answer: a management problem

1. Ping the host's management address, and check DNS in both directions.
2. Open `https://<host>/ui`.
3. If that works, check the firewall between the host and vCenter. The host sends heartbeats to vCenter on UDP 902.
4. Right-click the host, then **Connection → Connect**.

More steps: [KB 344682](https://knowledge.broadcom.com/external/article/344682).

## Step 3: VMs don't answer: the host is down

1. Open the remote console, and take a **screenshot** before you touch anything. A purple screen shows the cause.
2. Check power, memory, disk, network card and temperature in the hardware log.
3. Check that HA restarted the VMs. Start the others by hand on a healthy host, most important first.

!!! danger "Before you start a VM on another host"
    Make sure that the old host is really off, or that the VM isn't running there. The same VM must never run twice.

## Step 4: vSAN clusters

Missing data gets rebuilt after 60 minutes by default. If the host comes back sooner, only the changes are copied. Don't put another host into maintenance mode. See [vSAN Degraded Objects](vsan-degraded-objects.md).

## Step 5: Collect, repair, return

1. Collect the hardware log, screenshot, vCenter events and host logs: [Evidence Collection](evidence-collection.md).
2. Open a case with the hardware vendor or with Broadcom.
3. After the repair, start the host in **maintenance mode**, check it, then take it back.

## Verify

- [ ] All hosts are **Connected**, and HA is on
- [ ] All affected VMs run, and their owners have checked them
- [ ] vSAN: no resync, no unhealthy objects
- [ ] The cause is known, or a case is open

## See also

- [Scenario: ESXi host disconnected](../../topics/scenarios/esxi-host-disconnected.md)
- [Scenario: purple screen](../../topics/scenarios/psod-esxi-kernel-panic.md)
- [Decision tree: host down](../../reference/quick-reference/decision-tree-host-down.md)
- [Runbooks](index.md)
