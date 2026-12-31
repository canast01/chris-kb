---
tags:
  - dell
  - powerpath
  - security
description: "PowerPath ports: none on the host itself, and 9083, 5989 and 443 for the PowerPath Management Appliance (PPMA)."
---
# PowerPath — Ports

<div class="kb-summary">
PowerPath itself needs no open port. Only the optional management appliance does.

*Applies to: PowerPath 7.x, and the PowerPath Management Appliance (PPMA)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Your browser"
p: "PowerPath\nappliance (PPMA)"
h: "Linux and\nWindows hosts"
e: "ESX hosts"
v: "vCenter"
a -> p: "443"
p <-> h: "9083"
p -> e: "5989"
p -> v: "443"
```

## PowerPath on a host

No port. It works below the file system, and uses the connections that you already have:

- **Fibre Channel:** no IP ports
- **iSCSI:** TCP 3260 to the array, the same as without PowerPath

## The management appliance (PPMA)

It's optional, and shows many hosts in one place. For VMware hosts it also handles the licenses.

| Port | Between | For |
|---|---|---|
| 443 TCP | Your browser → PPMA | Web page |
| 443 TCP | PPMA → vCenter | List of hosts. You can set another port |
| 5989 TCP | PPMA → ESX hosts | Management (CIM) |
| 9083 TCP | PPMA ↔ hosts that aren't ESX | Management. The host's own firewall must allow it too |
| 27010 TCP | Inside PPMA only | License service. **Don't open it** |

!!! warning "Our old list was wrong"
    It named 8443 and 9988. We found no source for them for this product. If you opened them for PPMA, check if anything uses them, and close them.

The list comes from Dell's article and older guides. PPMA in a container also uses port 20710. **Compare it with the guide for your version** before you change a firewall.

## Test

From a Linux host:

```bash
nc -zv <ppma> 9083
```

Source: [Dell: port reservation for PPMA](https://www.dell.com/support/kbdoc/en-us/000019506/port-reservation-for-dell-emc-powerpath-management-appliance).

## See also

- [How It Works](how-it-works.md)
- [Hardening](../security/hardening.md)
