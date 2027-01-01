---
description: "VCF 9.0 health checks: sos --health-check and focused checks, Fleet Management tasks, password alerts and backups, from Broadcom's documentation."
tags:
  - operations
  - vcf
  - vmware

---
# VCF — Health Checks

<div class="kb-summary">
Health checks for VCF 9.0 from Broadcom's guide: run the sos tool's health checks on the SDDC Manager appliance, check failed workflows in Fleet Management > Tasks, password and certificate alerts, and recent backups.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page used an SDDC Manager API path that doesn't exist; it's been replaced with the
documented sos checks. SSH to SDDC Manager (its local OS account is `vcf`), then `su` to root.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "sos --health-check"
n_b: "Fleet Management >\nTasks"
n_c: "Password and\ncertificate alerts"
n_d: "Last backup"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Run This Routine

1. On the SDDC Manager appliance, run the health checks (after deployment, run sos only on SDDC Manager):

```bash
cd /opt/vmware/sddc-support
./sos --health-check --short
./sos --certificate-health
./sos --ntp-health
```

```text title="What to look for"
--short shows only failures and warnings, so an empty result list is good. --certificate-health flags certificates
near or past expiry; --ntp-health flags components whose time differs from the NTP server.
```

2. In the VCF Operations console, **Fleet Management > Tasks**: no failed workflows.
3. **Fleet Management > Passwords**: no expiry or connection alerts (this view refreshes once a day; the SDDC Manager
   API is real-time).
4. **Administration > SDDC Manager > Backup Settings**: the last backup succeeded.

## Verify

- sos reports no failures, no failed tasks, and a recent backup

---

## See also

- [VCF Troubleshooting — Common Issues](../../troubleshooting/common-issues/)
- [VCF — Procedures](../procedures/)
- [VCF Operations — CLI Reference](../cli-reference/)
