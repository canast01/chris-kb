---
tags:
  - vmware
  - labs
description: "Lab 4: a nested VMware Cloud Foundation 5 management domain with Cloud Builder. What you need, and what is different in VCF 9."
---
# Lab 4 — VCF 5

<div class="kb-summary">
The management domain of VMware Cloud Foundation 5, on four nested hosts.

*Applies to: Test labs only, never production*
</div>

!!! danger "Not for VCF 9"
    VCF 9 has no Cloud Builder. It uses the *VCF Installer*, and the steps in this guide don't fit. For VCF 9, follow Broadcom's guide for your version.

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="guide/">
  <strong>Open the step-by-step guide</strong>
  <span>All steps on one page.</span>
</a>

</div>

## What you need

| | |
|---|---|
| Real server | 256 GB memory, 32 cores, 2 TB fast disk |
| Nested hosts | Four, in **exactly** the version of the VCF release |
| Cloud Builder | In the version of the VCF release |
| Workbook | The Excel file from Broadcom with all names, addresses and passwords |
| DNS | Both directions, for every part |
| Time | Half a day or more |

## The way

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
h: "Four nested hosts"
d: "DNS, time, networks"
w: "Fill in the workbook"
v: "Check it in\nCloud Builder"
b: "Build"
h -> d -> w -> v -> b
v -> d: "errors"
```

## Networks

You need networks for management, vMotion, vSAN, and the NSX tunnels of hosts and Edge nodes. In a lab, they can share one port group on the real server, when that port group lets **all VLANs** through.

## Done when

- [ ] SDDC Manager opens, and shows the management domain without errors
- [ ] You have signed in to vCenter and NSX too

!!! warning "The workbook holds all passwords"
    Don't share it, and delete it when the lab is finished.

## Where to get the software

VMware Customer Connect is **closed**. Downloads are now in the [Broadcom Support Portal](https://support.broadcom.com/), and most of them need a paid contract. Look at what your account can download **before** you plan the lab.

## See also

- [VCF Architecture](../../virtualization/vmware/products/vmware-cloud-foundation/architecture/index.md)
- [Lab 2: vSAN](../vsan-2node/index.md)
- [Lab 3: NSX](../nsx-nested/index.md)
