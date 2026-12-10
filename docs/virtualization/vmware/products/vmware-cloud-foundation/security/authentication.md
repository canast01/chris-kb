---
description: "VCF 9.0 authentication: VCF Identity Broker, SSO models and the move from VMware Identity Manager, from Broadcom's documentation."
tags:
  - security
  - vcf
  - vmware
---
# VCF — Authentication

<div class="kb-summary">
Sign-in for VCF 9.0: VCF Identity Broker connects an identity provider to the fleet's components for single sign-on, in a fleet-wide, cross-instance or single-instance model; VMware Identity Manager has no upgrade path and is replaced by Identity Broker.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    U["User"] --> IdP["Identity provider"] --> B["VCF Identity Broker"] --> C["vCenter, NSX,<br/>VCF Operations, Automation"]
```

## Single Sign-On

- VCF Identity Broker connects an identity provider (IdP) to the fleet's components for single sign-on.
- Broadcom's design documentation describes three models: fleet-wide single sign-on, cross-instance single sign-on, and
  single-instance single sign-on.
- A VCF Instance can be moved to a different Identity Broker by deregistering its components under **Component
  Configuration** and registering them again.

## From VCF 5.x

Workspace ONE Access (VMware Identity Manager) can't be upgraded to 9.0. Deploy VCF Identity Broker, and keep vIDM
and its Aria Suite Lifecycle 8.x instance while VCF Automation 9.0 still uses vIDM.

---

## See also

- [VMware Cloud Foundation — Access Control](../access-control/)
- [VCF — Hardening](../hardening/)
