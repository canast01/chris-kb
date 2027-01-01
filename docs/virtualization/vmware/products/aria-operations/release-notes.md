---
description: "Aria Operations release notes: 8.18.0 to 8.18.8 and upgrade notes, from Broadcom's documentation."
tags:
  - aria-operations
  - vmware

---
# Aria Operations — Release Notes

<div class="kb-summary">
VMware Aria Operations 8.18 releases in Broadcom's documentation, 8.18.0 to 8.18.8, with upgrade points: replace remote collectors with cloud proxies before 8.16, and expect out-of-the-box content to be overwritten. From VCF 9.0 the product is VCF Operations.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Releases

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "8.18.0"
n_b: "8.18.1 to 8.18.7"
n_c: "8.18.8"
n_d: "VCF Operations 9.x"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Release | Notes | Source |
|---|---|---|
| 8.18.8 | Latest in the 8.18 documentation | [8.18 documentation (PDF)](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf) |
| 8.18.1 to 8.18.7 | Maintenance releases; each has its own release notes in the PDF | Same PDF |
| 8.18.0 | Base release | Same PDF |

## Upgrade Notes

- Remote collectors must be replaced by cloud proxies before upgrading to 8.16 or later (KB 83059).
- Upgrades overwrite changes made to out-of-the-box content; clone or export it first.
- See [Install and Upgrade](operations/install-upgrade.md).
