---
tags:
  - vmware
  - labs
description: "Lab 3: one NSX Manager, two prepared hosts, an overlay segment and a firewall rule, on top of Lab 1."
---
# Lab 3 — NSX

<div class="kb-summary">
A network that exists only in software, and a firewall rule between two VMs.

*Applies to: Test labs only, never production*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="guide/">
  <strong>Open the step-by-step guide</strong>
  <span>All steps on one page.</span>
</a>

</div>

## What you need

| | |
|---|---|
| First | [Lab 1](../nested-esxi/index.md) is finished |
| Real server | 96 GB memory |
| NSX Manager | One is enough for a lab. Production needs three |
| Network | MTU of **at least 1600** on the whole way between the hosts |
| Second network card | One for management and one for NSX, on each nested host |
| Time | 2 to 3 hours |

## What you build

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
m: "NSX Manager"
h1: "Host 1" {
  v1: "VM web"
}
h2: "Host 2" {
  v2: "VM db"
}
m -> h1: "settings"
m -> h2: "settings"
h1 <-> h2: "Geneve tunnel"
```

The two VMs are in the same network, although they run on different hosts. Then you block the traffic between them with one rule.

## Done when

- [ ] Both hosts show *Success* in NSX Manager
- [ ] The VMs reach each other on **different** hosts
- [ ] After your rule, they don't. After you remove it, they do again

## Where to get the software

VMware Customer Connect is **closed**. Downloads are now in the [Broadcom Support Portal](https://support.broadcom.com/), and most of them need a paid contract. Look at what your account can download **before** you plan the lab.

## See also

- [NSX Cheat Sheet](../../reference/cheat-sheets/nsx.md)
- [Which NSX design?](../../reference/decision-trees/nsx-topology.md)
- [How the network parts connect](../../reference/interaction-map/network.md)
