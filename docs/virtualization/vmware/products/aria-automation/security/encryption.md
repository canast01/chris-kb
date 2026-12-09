---
description: "Aria Automation encryption: certificates through Lifecycle, vracli certificate ingress, cluster certificate names and FIPS, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - security
  - vmware

---
# Aria Automation — Encryption

<div class="kb-summary">
Certificates and encryption in VMware Aria Automation 8.18: certificates are usually replaced through Aria Suite Lifecycle, vracli certificate ingress manages the ingress certificate on the appliance, and FIPS mode is controlled with vracli security fips.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Replacing certificates restarts services; plan a window.

```mermaid
flowchart LR
    L["Lifecycle Locker:<br/>certificate"] --> A["Replace on<br/>Aria Automation"]
    V["vracli certificate<br/>ingress"] --> A
    F["vracli security fips"] --> A
```

## Certificates

- For clustered deployments, the certificate's subject alternative names must cover the load balancer VIP name and each
  appliance name, as in the guide's reference architecture.
- Replace certificates with Aria Suite Lifecycle (Locker and the product's day-2 actions).
- On the appliance, `vracli certificate ingress --list` shows the ingress certificate chain.
- The guide has sections on certificates and DNS for single-node multi-organization and clustered deployments.

## FIPS

`vracli security fips` controls FIPS mode.

---

## See also

- [Aria Automation — Hardening](../hardening/)
- [Aria Automation — Health Checks](../../operations/health-checks/)
