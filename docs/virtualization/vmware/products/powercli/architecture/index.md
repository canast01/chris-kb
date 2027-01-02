---
tags:
  - architecture
  - powercli
  - vmware
description: "How VCF PowerCLI modules and connections work, and how to find commands for other products."
---
# PowerCLI — Architecture

<div class="kb-summary">
How VCF PowerCLI modules and connections work, and how to find commands for other products.

*Applies to: VCF PowerCLI 9.1*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Module structure, connection model, session handling, and vSphere API binding.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Multi-product support: NSX, vSAN, vCD, HCX, Site Recovery Manager, and vROps.</span>
</a>

</div>

## In one picture

```d2
direction: down

vcf_powercli: "VCF PowerCLI" {shape: rectangle}
one_chosen_connection: "One chosen connection" {shape: rectangle}
product_api: "Product API" {shape: rectangle}
checked_result: "Checked result" {shape: rectangle}

vcf_powercli -> one_chosen_connection
one_chosen_connection -> product_api
product_api -> checked_result
```

