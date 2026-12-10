---
description: "VCF 9.0 integrations and the VCF 5.x to 9.0 component map, from Broadcom's documentation."
tags:
  - architecture
  - vcf
  - vmware
---
# VCF — Integrations

<div class="kb-summary">
How VCF 9.0 components map to VCF 5.x: Cloud Builder became the VCF Installer, Aria products became VCF Operations and VCF Automation components, Aria Suite Lifecycle became VCF Operations fleet management, and Workspace ONE Access is replaced by VCF Identity Broker.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## VCF 5.x to 9.0

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    CB["Cloud Builder"] --> VI["VCF Installer"]
    AL["Aria Suite Lifecycle"] --> FM["Fleet management"]
    WA["Workspace ONE Access"] --> IB["VCF Identity Broker"]
```

| VCF 5.x | VCF 9.0 |
|---|---|
| VMware Cloud Builder | VCF Installer |
| SDDC Manager | SDDC Manager |
| Aria Operations | VCF Operations |
| Aria Operations for Logs | VCF Operations for logs |
| Aria Operations for Networks | VCF Operations for networks |
| Aria Suite Lifecycle | VCF Operations fleet management |
| Workspace ONE Access | (none); VCF Identity Broker is new |
| HCX | VCF Operations HCX |
| Aria Automation, Cloud Director | VCF Automation |
| Aria Automation Orchestrator | VCF Operations orchestrator |
| vSphere with Tanzu | vSphere Supervisor |

Licensing is managed in VCF Operations, and across instances from the VCF Business Services console
(vcf.broadcom.com).

---

## See also

- [VMware Cloud Foundation — How It Works](../how-it-works/)
- [VMware Cloud Foundation — Deploy](../../deploy/)
