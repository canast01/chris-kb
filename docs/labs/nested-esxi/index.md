---
tags:
  - vmware
  - labs
description: "Lab 1: two ESXi hosts as virtual machines and a vCenter on one real server. What you need, and the addresses."
---
# Lab 1 — Nested ESXi

<div class="kb-summary">
Two ESXi hosts as VMs, and one vCenter. The other labs build on it.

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
| Real server | 64 GB memory, 8 cores with virtualization turned on in the BIOS, 500 GB fast disk |
| On the server | ESXi 8, or another version that fits your CPU |
| For each nested host | 2 to 4 vCPUs, and at least 8 GB memory |
| vCenter | Smallest size: 14 GB memory in version 8 |
| Time | 2 to 3 hours |

## The plan

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
s: "Real server" {
  direction: down
  v: "vCenter\n192.168.1.10"
  a: "Nested ESXi 1\n192.168.1.11"
  b: "Nested ESXi 2\n192.168.1.12"
  v -> a
  v -> b
}
```

The addresses are examples. **Check that nobody uses them,** and give the real server its own address, not the one of the router.

## Done when

- [ ] vCenter shows both nested hosts as *Connected*
- [ ] Both are in one cluster
- [ ] You can restart one, and it comes back

## Where to get the software

VMware Customer Connect is **closed**. Downloads are now in the [Broadcom Support Portal](https://support.broadcom.com/), and most of them need a paid contract. Look at what your account can download **before** you plan the lab.

## See also

- [Lab 2: vSAN](../vsan-2node/index.md)
- [ESXi Cheat Sheet](../../reference/cheat-sheets/esxi.md)
- [vCenter Cheat Sheet](../../reference/cheat-sheets/vcenter.md)
