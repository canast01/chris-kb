---
description: "VCF 9.0 architecture: private cloud, fleets, instances, domains and component nodes, from Broadcom's documentation."
tags:
  - architecture
  - vcf
  - vmware

---
# VCF — Architecture

<div class="kb-summary">
How VCF 9.0 is organised: a VCF private cloud holds one or more fleets; a fleet is managed by one VCF Operations and VCF Automation; each VCF Instance has SDDC Manager, NSX and a management domain plus optional workload domains.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Overview

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_f: "VCF fleet:\nVCF Operations, VCF Automation"
n_i1: "VCF Instance:\nSDDC Manager, NSX, vCenter"
n_i2: "VCF Instance"
n_m: "Management domain"
n_w: "Workload domains"
n_f -> n_i1
n_f -> n_i2
n_i1 -> n_m
n_i1 -> n_w
```

- [How It Works](how-it-works.md): constructs and component nodes
- [Design Standards](design-standards.md): domains, clusters and deployment models
- [Ports](ports.md): where Broadcom publishes port requirements
- [Integrations](integrations.md): what replaced the VCF 5.x components
