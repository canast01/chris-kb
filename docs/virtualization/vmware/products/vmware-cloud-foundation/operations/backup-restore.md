---
description: "VCF 9.0 backup and restore: methods per component, SFTP requirements, SDDC Manager backup schedule and restore order, from Broadcom's documentation."
tags:
  - operations
  - vcf
  - vmware

---
# VCF — Backup and Restore

<div class="kb-summary">
Backing up VCF 9.0 following Broadcom's guide: file-based backups to an external SFTP server for SDDC Manager, NSX Manager and vCenter, image-based backups for VCF Operations and its logs and networks add-ons, file-based for VCF Identity Broker and VCF Automation, on schedules set in VCF Operations.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page used a backup API call that doesn't exist; it's been removed.

- An external SFTP server is required to restore SDDC Manager file-based backups. It must support the SSH key types
  Broadcom lists (256-bit ECDSA, 2048-bit RSA, SHA-2 host key algorithms); SHA-1 isn't supported.
- Take extra backups before upgrades, after recoveries and after fixing failed workflows.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "SFTP target"
n_b: "SDDC Manager,\nNSX, vCenter"
n_c: "Image-based"
n_d: "VCF Operations,\nlogs, networks"
n_a -> n_b
n_c -> n_d
```

## Methods

| Component | Method |
|---|---|
| vCenter | File-based or image-based |
| NSX Manager (includes Edge configuration) | File-based |
| SDDC Manager | File-based or image-based |
| VCF Operations, for logs, for networks | Image-based |
| VCF Operations fleet management | File-based (kept on the appliance; copy it elsewhere) or image-based |
| VCF Identity Broker, VCF Automation | File-based |
| ESX | Not backed up |

## SDDC Manager Schedule

**Administration > SDDC Manager**, the VCF Instance, **Backup Settings > SDDC Manager Configurations > Backup
Schedule > Edit**. Broadcom's example: weekly on all days at 04:02, backup on state change, keep the last 7. **Backup
Now** tests it.

## Restore

Restore in dependency order with the most recent backups, following Broadcom's restore procedure for each component.

## Verify

- Backups land on the SFTP server, and fleet management backups are copied off the appliance

---

## See also

- [VCF — Procedures](../procedures/)
- [VCF Troubleshooting — Common Issues](../../troubleshooting/common-issues/)
- [VCF — Health Checks](../health-checks/)
