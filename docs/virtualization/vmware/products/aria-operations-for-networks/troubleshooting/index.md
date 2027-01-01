---
description: "Aria Operations for Networks 6.14 troubleshooting overview: CLI checks, data sources, support bundles and the support tunnel."
tags:
  - aria-networks
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Networks — Troubleshooting

<div class="kb-summary">
Troubleshooting Aria Operations for Networks 6.14: check service status and disk usage in the consoleuser CLI, collector pairing and data source errors, then create a support bundle and, if asked, enable the support tunnel for Broadcom support.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "show-service-status"
n_b: "Data source\nerrors"
n_c: "Support bundle"
n_d: "Broadcom case"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Pages

- [Common Issues](common-issues.md): symptoms and first checks
- [Diagnostics](diagnostics.md): CLI checks and support bundles
- [Escalation](escalation.md): what to gather, support tunnel
- [Known Issues](known-issues.md): documented limits
