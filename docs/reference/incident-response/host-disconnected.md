---
tags:
  - vmware
  - esxi
  - incident-response
description: "First actions when vCenter shows an ESXi host as Not Responding or Disconnected: check the VMs, never run a VM twice, then reconnect the host."
---
# INC-005: ESXi Host Disconnected from vCenter

<div class="kb-summary">
vCenter shows a host as *Not Responding* or *Disconnected*. First find out whether its VMs still run. That decides everything else.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Do its VMs\nanswer?" {shape: diamond}
b: "Only the link to\nvCenter is lost"
c: "Is the host\nreally off?" {shape: diamond}
d: "Check that HA restarted\nthe VMs elsewhere"
e: "Check network\nand storage"
a -> b: "yes"
a -> c: "no"
c -> d: "yes"
c -> e: "no"
```

| Situation | Priority |
|---|---|
| VMs don't answer | **P1** |
| VMs run, only vCenter lost the host | **P2** |

## First Ten Minutes

1. **Test the VMs,** not the host. Ping two or three of them, or ask an app owner.
2. **One host, or several?** Several at once point to the network, the storage or vCenter itself.
3. **Look at the remote console** (iDRAC, iLO). Take a screenshot before you touch anything.
4. **Check what HA did:** cluster → *Monitor* → *Events*. HA restarts VMs by itself after a host failure.
5. **Ask what changed:** network, firewall, certificates, patches.

## Don't

!!! danger "Never let a VM run twice"
    Before you start a VM on another host by hand, make sure that the old host is off, or that the VM isn't running there. Two copies of one VM can damage its data.

- **Don't restart the host while its VMs answer.** You would stop them
- **Don't run `services.sh restart`.** Broadcom warns against it with vSAN, NSX, LACP or shared graphics ([KB 320280](https://knowledge.broadcom.com/external/article/320280))
- **Don't remove the host from vCenter** to add it again. You lose its settings and history

## The VMs Run

1. Open `https://<host>/ui`. If it opens, the host is fine, and only the connection to vCenter is broken.
2. Right-click the host, then **Connection → Connect**.
3. It drops again after about a minute? The firewall probably blocks UDP 902 from the host to vCenter ([KB 318647](https://knowledge.broadcom.com/external/article/318647)).

Next steps, with commands: [Host disconnected](../../virtualization/vmware/operations/troubleshooting/host-disconnected.md).

## The VMs Don't Run

Follow the [Host Failure Runbook](../../virtualization/vmware/operations/runbooks/host-failure.md). A purple screen has [its own page](../../virtualization/vmware/topics/scenarios/psod-esxi-kernel-panic.md).

You can't empty a host that vCenter can't reach. vMotion needs vCenter.

## Verify

- [ ] The host stays **Connected** for ten minutes
- [ ] Every VM that was on it runs, **once**, and the owners have checked them
- [ ] HA, vSAN and NSX show no errors for this host
- [ ] The cause is written down

## See also

- [Incident playbooks](index.md)
- [ESXi host disconnected, step by step](../../virtualization/vmware/topics/scenarios/esxi-host-disconnected.md)
- [Not responding or disconnected? (Broadcom)](https://knowledge.broadcom.com/external/article/344682)
