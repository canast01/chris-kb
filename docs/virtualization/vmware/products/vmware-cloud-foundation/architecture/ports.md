---
description: "VCF 9.0 ports: main interface addresses and where Broadcom publishes full port lists."
tags:
  - vcf
  - vmware-cloud-foundation
  - networking
  - firewall
  - ports
  - sddc

---
# VCF — Ports

<div class="kb-summary">
Port requirements for VCF 9.0 are published per component by Broadcom; this page lists the addresses the documentation uses for the main interfaces and where to find the full port lists.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Interfaces

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system. Earlier versions of this page listed an SDDC Manager API path that doesn't exist; it's been removed.

```mermaid
flowchart LR
    A["Admin browser"] -->|"HTTPS 443"| O["VCF Operations"]
    A -->|"HTTPS 443"| I["VCF Installer"]
    A -->|"HTTPS 443"| V["vCenter /ui"]
    A -->|"HTTPS 443"| N["NSX Manager"]
```

| Interface | Address in Broadcom's documentation |
|---|---|
| VCF Installer | `https://<installer-fqdn>` (sign in as `admin@local`) |
| VCF Operations | `https://<vcf-operations-fqdn>`; administration at `/admin` |
| vCenter | `https://<vcenter-fqdn>/ui` |
| NSX Manager | `https://<nsx-manager-cluster-fqdn>` |
| SFTP backup target | SSH (the target must support the key types Broadcom lists) |

## Full Port Lists

Broadcom publishes the full port and protocol lists per product at [ports.broadcom.com](https://ports.broadcom.com/).
Check the list for your exact versions before you open firewalls.

---

## See also

- [VCF — Architecture](../how-it-works/)
- [VCF — Deploy](../../deploy/)
- [VCF — Operations](../../operations/)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
- [NSX — Ports](../../nsx/architecture/ports.md)
- [vSAN — Ports](../../vsan/architecture/ports.md)
