---
tags:
  - aws
  - architecture
  - vmware
description: "Overview of the Amazon EVS architecture pages: how it works, design rules, connections and ports."
---
# Amazon EVS: Architecture

<div class="kb-summary">
How EVS is built, what it can't do, and how it connects to your other networks.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

<div class="kb-grid">
  <a class="kb-card" href="how-it-works/">
    <span class="kb-card-title">How it works</span>
    <span class="kb-card-desc">Hosts, storage, networks and the two modes</span>
  </a>
  <a class="kb-card" href="design-standards/">
    <span class="kb-card-title">Design</span>
    <span class="kb-card-desc">Sizes, address plan, vSAN policies, limits</span>
  </a>
  <a class="kb-card" href="integrations/">
    <span class="kb-card-title">Integrations</span>
    <span class="kb-card-desc">Data center, other VPCs, HCX, AWS services</span>
  </a>
  <a class="kb-card" href="ports/">
    <span class="kb-card-title">Ports</span>
    <span class="kb-card-desc">What your network ACLs have to allow</span>
  </a>
</div>

## In one picture

```d2
direction: down

vm: "Your VMs on NSX networks"
nsx: "NSX: segments, Tier-1, Tier-0"
esx: "ESX hosts with vSAN or external storage"
vlan: "10 VLAN subnets in your VPC"
aws: "EC2 bare metal in one zone"

vm -> nsx: "network"
vm -> esx: "compute and disks"
nsx -> vlan: "uplink"
esx -> vlan: "management, vMotion, vSAN"
esx -> aws: "runs on"
```

