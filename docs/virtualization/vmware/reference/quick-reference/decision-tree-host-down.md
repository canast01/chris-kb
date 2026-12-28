---
tags:
  - reference
  - vmware
description: "A host shows Not responding or Disconnected: check its VMs, then power, network and agents."
---
# Decision Tree: Host Down

<div class="kb-summary">
A host is **Not responding** or **Disconnected**. Its VMs may still run fine, so check them first, and don't reboot the host.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Do its VMs answer?" {shape: diamond}
b: "Look at the console\n(iDRAC or iLO)"
c: "Purple screen?" {shape: diamond}
d: "Photo first,\nthen restart"
e: "No power, or a\nhardware error:\ncall the vendor"
f: "Does the host\nanswer a ping?" {shape: diamond}
g: "Management network:\ncable, switch, VLAN"
h: "Connect it again\nin vCenter"
i: "Still fails: port 902,\nDNS, time, agents"

a -> b: no
b -> c
c -> d: yes
c -> e: no
a -> f: yes
f -> g: no
f -> h: yes
h -> i
```

| Result | Go to |
|---|---|
| VMs answer, and the host too | [Host disconnected](../../operations/troubleshooting/host-disconnected.md) |
| VMs are down | [Host failure runbook](../../operations/runbooks/host-failure.md) |
| Purple screen | [ESXi crash](../../topics/scenarios/psod-esxi-kernel-panic.md) |
| HA didn't restart a VM | [VM inaccessible after HA](../../topics/scenarios/vm-inaccessible-ha-failover.md) |
| Several hosts at once | Look at the network, the storage or vCenter first |

!!! danger "Three things not to do"
    - **Don't reboot the host** to repair the connection. Its running VMs would stop
    - **Don't run `services.sh restart`** on hosts with vSAN, NSX, LACP or shared graphics ([KB 320280](https://knowledge.broadcom.com/external/article/320280)). An older version of this page told you to
    - **Don't remove the host from vCenter**

## See also

- [Escalation checklist](escalation-checklist.md)
- [Quick reference](index.md)
