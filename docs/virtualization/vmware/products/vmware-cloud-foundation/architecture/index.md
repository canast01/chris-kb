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

```mermaid
flowchart LR
    F["VCF fleet:<br/>VCF Operations, VCF Automation"] --> I1["VCF Instance:<br/>SDDC Manager, NSX, vCenter"]
    F --> I2["VCF Instance"]
    I1 --> M["Management domain"]
    I1 --> W["Workload domains"]
```

- [How It Works](how-it-works.md): constructs and component nodes
- [Design Standards](design-standards.md): domains, clusters and deployment models
- [Ports](ports.md): where Broadcom publishes port requirements
- [Integrations](integrations.md): what replaced the VCF 5.x components
