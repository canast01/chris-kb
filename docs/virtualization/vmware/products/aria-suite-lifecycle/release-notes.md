---
description: "Aria Suite Lifecycle release notes: 8.18, the product support pack and Patches 1 to 10, from Broadcom's documentation."
tags:
  - aria-lcm
  - vmware

---
# Aria Suite Lifecycle — Release Notes

<div class="kb-summary">
VMware Aria Suite Lifecycle 8.18 releases listed in Broadcom's documentation: 8.18, a product support pack, and patches up to Patch 10. From VCF 9.0 this function is part of VCF Operations.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Releases

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "8.18"
n_b: "Product support pack"
n_c: "Patches 1 to 10"
n_d: "VCF 9.x"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Release | Notes | Source |
|---|---|---|
| 8.18 Patch 10 | Latest in the 8.18 documentation. Snapshot first; install the VMware Identity Manager 3.3.7 security patch first if Lifecycle manages it (KB 456519) | [8.18 documentation (PDF)](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf) |
| 8.18 Patches 1 to 9 | Earlier patches (there's no Patch 4 in the list) | Same PDF |
| 8.18 Product Support Pack | Adds support for newer product versions | Same PDF |
| 8.18 | Base release | Same PDF |

Patch files are named `vrslcm-8.##.0-PatchX.patch`. See [Install and Upgrade](operations/install-upgrade.md).
