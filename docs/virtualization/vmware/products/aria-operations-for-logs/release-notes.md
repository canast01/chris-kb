---
description: "Aria Operations for Logs release notes: 8.18 maintenance releases up to 8.18.8 (November 2026) and the move to VCF Operations, from Broadcom's documentation."
tags:
  - aria-logs
  - vmware

---
# Aria Operations for Logs — Release Notes

<div class="kb-summary">
VMware Aria Operations for Logs 8.18 maintenance releases listed in Broadcom's 8.18 documentation, with the latest, 8.18.8, from November 2026. From VCF 9.0 the product continues as part of VCF Operations.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Releases

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "8.18"
n_b: "8.18.1 ... 8.18.7"
n_c: "8.18.8\n(Nov 2026)"
n_d: "VCF 9.x\nVCF Operations"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Release | Date or build | Source |
|---|---|---|
| 8.18.8 | 19 November 2026, build 25746026 | [8.18 documentation (PDF)](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf) |
| 8.18.7 | 27 May 2026, build 25423541 | Same PDF |
| 8.18.6, 8.18.5, 8.18.4, 8.18.3, 8.18.1, 8.18 | Earlier maintenance releases | Same PDF |

Read the release notes for your target version before upgrading. Upgrades must follow the
[incremental path](operations/install-upgrade.md).
