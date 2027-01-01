---
tags:
  - operations
  - vxrail
description: "Check one VxRail node from top to bottom: vCenter, VxRail views, vSAN disks, iDRAC and the VxRail API, with commands that only read."
---
# VxRail — Check One Node

<div class="kb-summary">
Is this one node really healthy? Five places to look, all only reading.

*Applies to: Dell VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "vCenter:\nconnected, no alarms"
b: "VxRail pages:\nparts and versions"
c: "vSAN:\ndisks and copying"
d: "iDRAC:\nthe hardware itself"
a -> b -> c -> d
```

Use it when one node behaves differently, or before and after work on it. For the whole cluster, use [Health Checks](health-checks.md).

## Before you begin

- A read-only account in vCenter is enough for the first three
- For iDRAC and SSH you need their own accounts

## Where to look

| Place | What's good |
|---|---|
| **vCenter**, the host's *Summary* and *Monitor* | Connected, no alarms, time is right |
| **vCenter**, the cluster's *VxRail* pages | Node, disks, network cards and power are healthy. No part has a different version |
| **vSAN**, *Monitor > vSAN > Skyline Health* | No error names this node |
| **vSAN**, *Resyncing Objects* | Empty |
| **iDRAC** of this node | No warning for power, fans, memory or disks, and nothing new in the hardware log |

vCenter and iDRAC can disagree. **For broken parts, believe iDRAC**, and show its log to Dell.

## With commands

On the node, over SSH:

```bash
esxcli system version get          # same build as the other nodes?
esxcli hardware platform get       # model and service tag
esxcli network nic list            # all ports up, with the right speed?
esxcli vsan storage list           # are all disks there?
esxcli system time get             # right time? (UTC)
```

All nodes at once, from the VxRail API (it asks for the password):

```bash
curl -s --cacert "$CA" --user administrator@vsphere.local https://vxm.example.local/rest/vxm/v1/hosts
```

Compare the node with one that works well. The difference is often the answer.

## What you may find

| Finding | Next step |
|---|---|
| A disk, fan or power supply is broken | Open a Dell service request, with the iDRAC log |
| Another version than the other nodes | Don't install single packages. Ask Dell how to bring it back in line |
| A network port is down | Check cable and switch port **with the network team** |
| vSAN is copying | Wait. Don't restart anything meanwhile |
| Only the VxRail pages show nothing | [VxRail Manager may be the problem](../troubleshooting/manager-unavailable.md), not the node |

Nothing here was run on a production system.

Sources: [Dell: VxVerify](https://www.dell.com/support/kbdoc/en-us/000021527/vxrail-how-to-run-vxverify).

## See also

- [Take One Node Out of Service](node-maintenance.md)
- [Health Checks](health-checks.md)
- [Host Alerts](../troubleshooting/host-alerts.md)
- [Support Case](support-case-prep.md)
