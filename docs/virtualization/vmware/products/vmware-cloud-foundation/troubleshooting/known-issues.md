---
description: "VCF 9.0 known limits: vIDM and Aria Operations for Logs upgrade gaps, fleet management backups, express patches and NSX convergence, from Broadcom's documentation."
tags:
  - troubleshooting
  - vcf
  - vmware
  - known-issues
  - vcf-5

---
# VCF — Known Issues

<div class="kb-summary">
Documented VCF 9.0 limits and upgrade gaps from Broadcom's guide: no upgrade path for VMware Identity Manager or Aria Operations for Logs, Aria Suite Lifecycle replaced by fleet management, fleet management backups kept on the appliance, and express patches not applied by the installer.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Issues

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Check Broadcom's release notes for issues in your exact version.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_e: "Limit"
n_t: "Find in table"
n_f: "Workaround"
n_e -> n_t
n_t -> n_f
```

| Limit | What to do |
|---|---|
| VMware Identity Manager has no upgrade path to 9.0 | Deploy VCF Identity Broker; keep vIDM while VCF Automation 9.0 uses it |
| Aria Operations for Logs has no upgrade path | Redeploy VCF Operations for logs 9.0 |
| Aria Suite Lifecycle has no upgrade path | A VCF Operations fleet management appliance takes over |
| Fleet management file-based backups stay on the appliance | Copy them elsewhere, or they're lost with the VM |
| VCF Installer doesn't apply express patches | Apply them manually after deployment |
| NSX converging (9.0.0) | Not supported in 9.0.0; some NSX 4.1.0.2+ deployments can converge from 9.0.1 |

---

## See also

- [VMware VCF — Common Issues](../common-issues/)
- [VMware vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
- [VMware NSX — Known Issues](../../nsx/troubleshooting/known-issues.md)
- [VMware vSAN — Known Issues](../../vsan/troubleshooting/known-issues.md)
