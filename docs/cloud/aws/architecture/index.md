---
tags:
  - architecture
  - aws
description: "AWS architecture: how it works, design standards, connections to other systems, and ports."
---
# AWS Architecture

<div class="kb-summary">
How a solid AWS platform is built: separate accounts, a central network, systems in at least two zones, and logs and backups in accounts of their own.

*Applies to: AWS*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="how-it-works/"><strong>How it works</strong><span>Regions, zones, accounts and recovery.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design standards</strong><span>Rules, and how they are enforced.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Directory, data center, SIEM, GitHub and Terraform.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>What has to be open, and how to test it.</span></a>
</div>

## In one picture

```d2
direction: down

m: "Management account\nonly bill and policies"
c: "Central accounts" {
  n: "Network"
  s: "Security"
  l: "Logs"
  b: "Backup"
}
w: "Accounts for systems" {
  p: "Production"
  t: "Test"
}
d: "Data center"

m -> c
m -> w
w.p -> c.l: "logs"
w.p -> c.b: "copies"
c.s -> w.p: "watches"
c.n -> w: "Transit Gateway"
c.n <-> d: "VPN, Direct Connect"
```

