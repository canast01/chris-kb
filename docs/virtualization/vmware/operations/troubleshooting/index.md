---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "Start here when something in vSphere is broken: find out how much is affected, then open the right page."
---
# Virtualization Troubleshooting

<div class="kb-summary">
Something is broken. Find out how much is affected, then open the page for your symptom.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "What is affected?" {shape: diamond}
b: "One VM"
c: "One host"
d: "Several hosts\nor VMs"
e: "Only vCenter\nor the login"
b1: "Slow, no network,\nor won't start"
c1: "Host disconnected"
d1: "Look for what they share:\ndatastore, network, vSAN"
e1: "VMs keep running.\nLogin or certificate"

a -> b
a -> c
a -> d
a -> e
b -> b1
c -> c1
d -> d1
e -> e1
```

## First questions

- **Ask first: what changed?** Look at **Monitor → Tasks and Events** for the last 24 hours
- **Write down** the exact error, the time and the names of the affected objects
- **Access:** vCenter, and SSH to the host if you need its logs
- **Read before you restart.** A restart can remove the evidence: [Evidence Collection](../runbooks/evidence-collection.md)

## Choose your symptom

<div class="kb-grid kb-grid-7">

<a class="kb-card" href="vm-performance-issue/">
  <strong>VM Performance Issue</strong>
  <span>A VM is slow, doesn't start, or its disk is full.</span>
</a>

<a class="kb-card" href="host-disconnected/">
  <strong>Host Disconnected</strong>
  <span>A host is disconnected or not responding.</span>
</a>

<a class="kb-card" href="datastore-inaccessible/">
  <strong>Datastore Issues</strong>
  <span>A datastore is gone, full or slow, or a file is locked.</span>
</a>

<a class="kb-card" href="network-connectivity-issue/">
  <strong>Network Connectivity Issue</strong>
  <span>A VM or host has no network, or vMotion fails.</span>
</a>

<a class="kb-card" href="certificate-issue/">
  <strong>Certificate Issue</strong>
  <span>A certificate has expired, or a product no longer trusts vCenter.</span>
</a>

<a class="kb-card" href="login-access-issue/">
  <strong>Login or Access Issue</strong>
  <span>Nobody can log in, only domain users can't, or rights are missing.</span>
</a>

<a class="kb-card" href="known-issues/">
  <strong>Known Issues</strong>
  <span>Common problems, their usual cause and the safe fix.</span>
</a>
</div>

## Other products

| Problem with | Go to |
|---|---|
| vSAN | [vSAN Degraded Objects](../runbooks/vsan-degraded-objects.md), [vSAN troubleshooting](../../products/vsan/troubleshooting/index.md) |
| NSX | [NSX troubleshooting](../../products/nsx/troubleshooting/index.md) |
| Horizon | [Horizon troubleshooting](../../products/horizon/troubleshooting/index.md) |
| Tanzu | [Tanzu troubleshooting](../../products/tanzu/troubleshooting/index.md) |
| VxRail | [VxRail troubleshooting](../../products/vxrail/troubleshooting/index.md) |
| SRM | [SRM troubleshooting](../../products/srm/troubleshooting/index.md) |

## First look at a host

These commands only read:

```bash
esxcli system version get
esxcli network nic list
esxcli storage core path list | grep -c 'State: dead'
esxcli hardware ipmi sel list | tail -40
esxcli vm process list
```

| Good | Bad |
|---|---|
| Every used network card is **Up** | A used card is **Down** |
| `0` dead paths | Any other number: [Datastore Issues](datastore-inaccessible.md) |
| No new hardware errors | New errors for memory, power or disks: call the hardware vendor |

## When to call support

- vSAN shows **inaccessible** objects
- The same host has crashed twice
- vCenter's database doesn't start
- You would have to delete or repair files by hand

Prepare the case: [Escalation Checklist](../../reference/quick-reference/escalation-checklist.md).

## See also

- [Incident Response Runbook](../runbooks/incident-response.md)
- [Scenarios](../../topics/scenarios/index.md)
- [Emergency checks](../../reference/quick-reference/emergency-checks.md)
