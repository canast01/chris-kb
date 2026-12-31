---
tags:
  - architecture
  - linux
description: "Linux server architecture: kernel, storage and network layers, design standards, integrations and ports."
---
# Linux — Architecture

<div class="kb-summary">
How a Linux server is put together, and how to plan one.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>The kernel, storage and network layers.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Names, time, logs, packages and SSH.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Active Directory, storage, monitoring and backup.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Firewall ports for management, monitoring and updates.</span>
</a>

</div>

## The layers

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
app: "Apps and containers"
sys: "systemd\n(starts and watches services)"
k: "Linux kernel"
st: "Storage: file system,\nLVM, multipath"
net: "Network: bond, VLAN,\nfirewall"
app -> sys -> k
k -> st
k -> net
```

## Sizes

There's no correct size for "a Linux server". Start with what the app's vendor asks for, measure, and then change it. On a virtual machine it's easy to add processors and memory later, so **start small**.

For a new server, choose a version with years of support left. See [Support dates](../index.md#support-dates).
