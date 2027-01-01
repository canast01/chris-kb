---
description: "VCF 9.0 common issues: deployment failures, locked installer account, password remediation, certificates and daily refresh, from Broadcom's documentation."
tags:
  - troubleshooting
  - vcf
  - vmware
search:
  boost: 1.5

---
# VCF — Common Issues

<div class="kb-summary">
Common VCF 9.0 problems and first checks from Broadcom's guide: deployment validation failures, a locked installer account, password errors after a direct change, certificate expiry, and stale password data in VCF Operations.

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
n_s: "Symptom"
n_c: "First check"
n_f: "Fix"
n_s -> n_c
n_c -> n_f
```

| Symptom | First check |
|---|---|
| Deployment validation fails | `/var/log/vmware/vcf/domainmanager/domainmanager.log` on the VCF Installer, and `./sos --health-check` there |
| VCF Operations or Automation deployment fails | `/var/log/vrlcm/vmware_vrlcm.log` on the fleet management appliance |
| Installer local account locked | On the installer VM, `systemctl restart commonsvcs`, then wait about 5 minutes |
| Errors after a password was changed on a component | Remediate the password in Fleet Management > Passwords |
| Certificate alerts | Fleet Management > Certificates > Certificate Alerts; `./sos --certificate-health` |
| Password status looks out of date | VCF Operations refreshes it daily; the SDDC Manager API is real-time |

---

## See also

- [VCF Troubleshooting — Diagnostics](../diagnostics/)
- [VCF Troubleshooting — Escalation](../escalation/)
- [VCF — Health Checks](../../operations/health-checks/)
