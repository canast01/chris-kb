---
tags:
  - reference
  - vmware
description: "A VM has no network: check its adapter, port group and VLAN, then the route, the firewall and the MTU."
---
# Decision Tree: VM Network Issue

<div class="kb-summary">
A VM can't reach something. Find out how far it gets: its own adapter, the gateway, or the target.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Is the adapter\nconnected?" {shape: diamond}
b: "Connect it, and check\nthe port group"
c: "Can it ping\nits gateway?" {shape: diamond}
d: "Do other VMs on the\nsame host and network\nwork?" {shape: diamond}
e: "Check the VM:\nIP, mask, guest firewall"
f: "Check VLAN, uplinks,\nor the NSX segment"
g: "Does it work by IP,\nbut not by name?" {shape: diamond}
h: "DNS"
i: "Do small packets work,\nbut large ones fail?" {shape: diamond}
j: "MTU"
k: "Route or firewall"

a -> b: no
a -> c: yes
c -> d: no
d -> e: yes
d -> f: no
c -> g: yes
g -> h: yes
g -> i: no
i -> j: yes
i -> k: no
```

**A gateway may be set up not to answer a ping.** So test a second address too.

| Result | Go to |
|---|---|
| Adapter, port group or VLAN | [A VM has no network](../../operations/troubleshooting/network-connectivity-issue.md#a-vm-has-no-network) |
| Packets get lost | [Packets get lost](../../operations/troubleshooting/network-connectivity-issue.md#packets-get-lost) |
| NSX segment or tunnel | [NSX connectivity](../../topics/scenarios/nsx-connectivity-broken.md) |
| NSX firewall | [Firewall blocks an app](../../topics/scenarios/nsx-dfw-blocking-application-traffic.md) |
| Nothing gets out of NSX | [Edge failure and BGP](../../topics/scenarios/nsx-edge-failure-bgp-down.md) |

## Quick tests in the guest

```bash
ip addr; ip route                   # address and gateway
ping -c 4 <gateway>
getent hosts app.example.com        # does the name work?
ping -M do -s 1472 -c 4 <target>    # full packet for MTU 1500
```

On Windows, use `ipconfig /all`, `Test-NetConnection <target> -Port 443`, and `ping -f -l 1472 <target>`.

**Test the real port of the app.** A ping can work while the firewall blocks the app, and the other way round.

## See also

- [Network validation](../../operations/runbooks/network-validation.md)
- [Escalation checklist](escalation-checklist.md)
