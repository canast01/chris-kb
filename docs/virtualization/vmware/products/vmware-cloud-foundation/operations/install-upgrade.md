---
description: "VCF 9.0 upgrades: prerequisites, management components first, core component order, component upgrade paths and logs, from Broadcom's documentation."
tags:
  - operations
  - vcf
  - vmware
---
# VCF — Install and Upgrade

<div class="kb-summary">
Upgrading to VCF 9.0 following Broadcom's guide: the management domain must be on VCF 5.0 or later; first get VCF Operations, fleet management and the collector on version 9, then upgrade SDDC Manager, NSX, vCenter and ESX hosts in that order.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page used SDDC Manager API paths that don't exist; they've been removed.

- The management domain must be on VCF 5.0 or later; older versions upgrade to 5.x first.
- Snapshot management VMs, and back up everything, before you start.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "VCF Operations,\nfleet mgmt, collector\non 9"
n_b: "SDDC Manager"
n_c: "NSX"
n_d: "vCenter"
n_e: "ESX hosts"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Install

See [Deploy](../deploy/index.md).

## Upgrade the Management Domain

1. Upgrade or deploy VCF Operations, the VCF Operations fleet management appliance and the collector on version 9.
   Aria Suite Lifecycle has no upgrade path; a fleet management appliance replaces it.
2. Download the upgrade bundles.
3. Upgrade the core components in order: SDDC Manager and VCF services, NSX Manager (and Global Manager), vCenter,
   then ESX hosts.
4. Remove the snapshots and back up the new components.

Workload domains can be upgraded before or after the management domain if their components stay compatible.

## Component Paths

| Component | Upgrade to 9.0 |
|---|---|
| VMware Identity Manager | No path; deploy VCF Identity Broker (keep vIDM while VCF Automation 9.0 still uses it) |
| Aria Operations for Logs | No path; redeploy VCF Operations for logs 9.0 |
| Others (Operations, Automation, Networks, HCX, NSX, vCenter, ESX, vSAN) | Yes |

## Verify

- Every component shows the target version in VCF Operations

---

## See also

- [VCF — Health Checks](../health-checks/)
- [VCF Troubleshooting — Common Issues](../../troubleshooting/common-issues/)
- [VCF — Procedures](../procedures/)
