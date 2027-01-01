---
description: "VCF 9.0 diagnostics: sos log collection options, health checks and log file paths, from Broadcom's documentation."
tags:
  - troubleshooting
  - vcf
  - vmware
search:
  boost: 1.5

---
# VCF — Diagnostics

<div class="kb-summary">
Collecting diagnostics for VCF 9.0 from Broadcom's guide: sos on SDDC Manager (or the VCF Installer during deployment) for health checks and log bundles, plus the domain manager and fleet management log files.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page used an invented sos path; Broadcom's path is `/opt/vmware/sddc-support`.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "SSH, su to root"
n_b: "cd /opt/vmware/\nsddc-support"
n_c: "./sos --collect-all-logs\n--zip"
n_a -> n_b
n_b -> n_c
```

## Collect Logs

From `/opt/vmware/sddc-support` as root:

| Need | Command |
|---|---|
| Everything, zipped | `./sos --collect-all-logs --zip` |
| One component | `./sos --sddc-manager-logs`, `--vc-logs`, `--nsx-logs`, `--esx-logs` |
| VCF Operations or fleet management | `./sos --operations-logs`, `./sos --operations-fleet-logs` |
| Custom location | add `--log-dir <dir>` |
| Skip the health check during collection | add `--no-health-check` |

## Log Files

| Log | Path |
|---|---|
| VCF Installer domain manager | `/var/log/vmware/vcf/domainmanager/domainmanager.log` |
| Fleet management | `/var/log/vrlcm/vmware_vrlcm.log` |

---

## See also

- [VCF Troubleshooting — Common Issues](../common-issues/)
- [VCF Troubleshooting — Escalation](../escalation/)
