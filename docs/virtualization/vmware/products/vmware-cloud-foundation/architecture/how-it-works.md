---
description: "How VCF 9.0 works: fleet, instance and domain constructs, component nodes and SDDC Manager's role, from Broadcom's documentation."
tags:
  - architecture
  - vcf
  - vmware
---
# VCF — How It Works

<div class="kb-summary">
How VCF 9.0 works: the first VCF Instance's management domain hosts the fleet-level VCF Operations and VCF Automation; each instance's SDDC Manager handles ESX, vCenter and NSX lifecycle, workload domains, certificates and passwords, mostly driven from VCF Operations.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Constructs

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_p: "VCF private cloud"
n_f: "Fleet(s)"
n_i: "VCF Instance(s)"
n_d: "Domains"
n_p -> n_f
n_f -> n_i
n_i -> n_d
```

| Construct | What it is |
|---|---|
| VCF private cloud | One or more VCF fleets |
| VCF fleet | Managed by one set of fleet components (VCF Operations, VCF Automation); holds one or more VCF Instances and can include standalone vCenter instances |
| VCF Instance | SDDC Manager, NSX, vCenter and ESX; a management domain plus optional workload domains |
| VCF domain | One vCenter, one or more clusters with vSphere HA and DRS, at least one distributed switch per cluster |

The management domain of the first VCF Instance hosts the fleet-level components.

## Component Nodes

| Node | Role |
|---|---|
| VCF Operations (+ collector) | Monitoring, licensing, and the console for most day-2 tasks |
| VCF Operations fleet management | Deploys and updates VCF Operations, VCF Automation and VCF Identity Broker |
| VCF Identity Broker | Connects an identity provider to the fleet for single sign-on |
| SDDC Manager | ESX, vCenter and NSX lifecycle, workload domains, vCenter import, stretched vSAN, certificates and passwords |
| NSX Manager and Edges | Networking; Edges give north-south connectivity and services |
| VCF Operations for logs, for networks, HCX | Optional add-ons |

---

## See also

- [VMware Cloud Foundation — Design Standards](../design-standards/)
- [VMware Cloud Foundation — Deploy](../../deploy/)
- [VMware Cloud Foundation — Integrations](../integrations/)
