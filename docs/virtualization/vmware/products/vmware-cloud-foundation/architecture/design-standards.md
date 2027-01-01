---
description: "VCF 9.0 design: fleet deployment models, simple versus high-availability components, domain rules and planning workbook, from Broadcom's documentation."
tags:
  - architecture
  - vcf
  - vmware
---
# VCF — Design Standards

<div class="kb-summary">
Design standards for VCF 9.0 from Broadcom's documentation: choose a fleet deployment model (single site, multiple sites, multiple regions), simple or high-availability management components, domains with vSphere HA and DRS, and size hosts with the Planning and Preparation Workbook.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Deployment Models

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Single site,\nminimal footprint"
n_b: "Single site"
n_c: "Multiple sites,\none region"
n_d: "Multiple regions"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

Broadcom's VCF Design documentation covers these fleet models: single site with minimal footprint, single site,
multiple sites in one region, multiple sites across regions, and multiple sites in one region plus more regions.

## Simple or High Availability

| Component | Simple | High availability |
|---|---|---|
| VCF Operations | Primary node | Primary, replica and data nodes |
| NSX Manager | 1 node | 3 nodes |
| VCF Automation | 1 node | 3 nodes |
| vCenter, collector, fleet management, SDDC Manager | 1 each | 1 each |

## Domain Rules

- Each domain has one vCenter and clusters with vSphere HA and DRS enabled.
- Use the Planning and Preparation Workbook for host counts; they depend on storage and the deployment model.
- Stateless ESX hosts aren't supported.

---

## See also

- [VMware Cloud Foundation — How It Works](../how-it-works/)
- [VMware Cloud Foundation — Deploy](../../deploy/)
