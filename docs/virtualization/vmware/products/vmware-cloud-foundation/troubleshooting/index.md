---
description: "VCF 9.0 troubleshooting overview: tasks, sos, logs and escalation, from Broadcom's documentation."
tags:
  - troubleshooting
  - vcf
  - vmware
search:
  boost: 1.5

---
# VCF — Troubleshooting

<div class="kb-summary">
Troubleshooting VCF 9.0: check Fleet Management tasks, run sos health checks on SDDC Manager, read the domain manager and fleet management logs, collect logs with sos, and open a case with Broadcom.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Fleet Management\n> Tasks"
n_b: "sos health"
n_c: "Logs"
n_d: "Broadcom case"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Pages

- [Common Issues](common-issues.md): symptoms and first checks
- [Diagnostics](diagnostics.md): sos log collection and log paths
- [Escalation](escalation.md): what to gather for Broadcom support
- [Known Issues](known-issues.md): documented limits and upgrade gaps
