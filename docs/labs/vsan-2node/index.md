---
tags:
  - vmware
  - labs
description: "Lab 2: a two-host vSAN cluster with a witness, on top of Lab 1. What you need, and how the witness works."
---
# Lab 2 — vSAN with Two Hosts

<div class="kb-summary">
Shared storage from the disks of two hosts, with a witness that breaks a tie.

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
| Real server | 64 GB memory |
| For each nested host | One small and one bigger virtual disk, for example 10 GB and 50 GB |
| Setting on each nested host | `disk.EnableUUID = TRUE` |
| Witness | The ready-made VM, in the **same version** as vSAN |
| Time | 1 to 2 hours |

## How it works

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Host 1\nfull copy"
b: "Host 2\nfull copy"
w: "Witness\nno data, only a vote"
a <-> b
w -> a
w -> b
```

- Every VM has a full copy on both hosts
- If the hosts can't see each other, the side with the witness carries on
- **The witness must not run on these two hosts.** It would fail together with one of them

This lab uses the older vSAN design with a cache disk (OSA). The newer one (ESA) has no cache disk, and needs other hardware.

## Done when

- [ ] vSAN health is green, except for warnings about hardware, which are normal here
- [ ] A test VM still runs after you turn off one host

## Where to get the software

VMware Customer Connect is **closed**. Downloads are now in the [Broadcom Support Portal](https://support.broadcom.com/), and most of them need a paid contract. Look at what your account can download **before** you plan the lab.

## See also

- [Lab 3: NSX](../nsx-nested/index.md)
- [vSAN Cheat Sheet](../../reference/cheat-sheets/vsan.md)
- [Which vSAN policy?](../../reference/decision-trees/vsan-policy.md)
