---
description: "VCF 9.0 escalation: what to gather, sos bundles and Broadcom support cases, from Broadcom's documentation."
tags:
  - troubleshooting
  - vcf
  - vmware
search:
  boost: 1.5

---
# VCF — Escalation

<div class="kb-summary">
Escalating VCF 9.0 problems: gather versions, failed task details from Fleet Management, and an sos log bundle from SDDC Manager, then open a case with Broadcom support.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page used support tools and service names that aren't in Broadcom's documents;
they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Versions, task\ndetails"
n_b: "sos bundle"
n_c: "Broadcom case"
n_a -> n_b
n_b -> n_c
```

## Gather

- VCF version and component versions (VCF Operations shows them)
- The failed task from Fleet Management > Tasks, with time and error
- `./sos --collect-all-logs --zip` from SDDC Manager ([Diagnostics](diagnostics.md))
- `./sos --health-check --short` output

## Open the Case

Open a case with Broadcom support and upload the bundle as the case instructions describe.

## Don't

- Don't change passwords directly on components without remediating them in VCF Operations.
- Don't run sos on the VCF Installer after deployment; use SDDC Manager.

---

## See also

- [VCF Troubleshooting — Diagnostics](../diagnostics/)
- [VCF Troubleshooting — Common Issues](../common-issues/)
