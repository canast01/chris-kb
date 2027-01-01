---
description: "VCF 9.0 procedures: password update and remediation, SFTP backup target, backup schedule and workload domains, from Broadcom's documentation."
tags:
  - operations
  - vcf
  - vmware

---
# VCF — Procedures

<div class="kb-summary">
Procedures for VCF 9.0 from Broadcom's guide: update, remediate and rotate passwords in VCF Operations, point SDDC Manager and NSX backups at an external SFTP server, schedule SDDC Manager backups, and create workload domains.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page used SDDC Manager API calls that don't exist and basic authentication; they've
been replaced with Broadcom's workflows. Check no workflows are running before password changes.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Fleet Management >\nPasswords"
n_b: "Update or\nRemediate"
n_c: "Administration >\nSDDC Manager"
n_d: "Backup Settings"
n_a -> n_b
n_c -> n_d
```

**Update a password**

**Fleet Management > Passwords**, choose VCF Management or a VCF Instance or domain, select the component and
**Update Password**. Update changes it on the component and everywhere it's used.

**Remediate a password**

If someone changed a password directly on a component, use **Remediate** in the same place to give VCF the new
password. One account at a time; you need Fleet Management Passwords: Manage and View.

**Rotate passwords**

Rotate sets auto-generated passwords on both sides; Broadcom lists it as an SDDC Manager action.

**Send backups to SFTP**

**Administration > SDDC Manager**, select the VCF Instance, **Backup Settings > Site Settings**, and enter the SFTP
server, directory and SHA256 fingerprint. By default backups stay on the SDDC Manager appliance.

**Create a workload domain**

Create it from VCF Operations, or with the VCF Operations API, or import an existing vCenter as a workload domain.

## Verify

- The change completes in Fleet Management > Tasks without errors

---

## See also

- [VCF — Health Checks](../health-checks/)
- [VCF Troubleshooting — Common Issues](../../troubleshooting/common-issues/)
- [VCF Operations — CLI Reference](../cli-reference/)
