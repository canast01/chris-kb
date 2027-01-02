---
tags:
  - architecture
description: "How OpenShift works, how to plan a cluster, and how it connects to other systems."
---
# OpenShift — Architecture

<div class="kb-summary">
How OpenShift works, how to plan a cluster, and how it connects to other systems.

*Applies to: OpenShift Container Platform 4.22*
</div>

<div class="kb-grid">
  <a class="kb-card" href="how-it-works/">
    <span class="kb-card-title">How It Works</span>
    <span class="kb-card-desc">Control plane topology, etcd, API server, scheduler, and operator pattern</span>
  </a>
  <a class="kb-card" href="design-standards/">
    <span class="kb-card-title">Design Standards</span>
    <span class="kb-card-desc">Node sizing, MachineSet design, storage class standards, and networking</span>
  </a>
  <a class="kb-card" href="integrations/">
    <span class="kb-card-title">Integrations</span>
    <span class="kb-card-desc">vSphere IPI, AWS IPI, LDAP/AD, Quay, ACM, and storage backends</span>
  </a>
</div>

## In one picture

```d2
direction: down

control_plane: "Control plane" {shape: rectangle}
nodes: "Nodes" {shape: rectangle}
network: "Network" {shape: rectangle}
storage: "Storage" {shape: rectangle}
integrations: "Integrations" {shape: rectangle}

control_plane -> nodes
nodes -> network
network -> storage
storage -> integrations
```

