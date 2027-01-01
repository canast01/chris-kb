---
tags:
  - architecture
  - windows
description: "Windows Server basics: the editions, Server Core or Desktop, and which roles run on which server."
---
# Windows Server — How It Works

<div class="kb-summary">
Windows Server basics: the editions, Server Core or Desktop, and which roles run on which server.

*Applies to: Windows Server 2019 / 2022*
</div>

## Overview

Windows Server delivers infrastructure services through **Roles** (major functions) and **Features** (supporting components) installed on top of the base OS. The current supported versions are 2019, 2022, and 2025, available in Standard and Datacenter editions. All server administration uses PowerShell, WinRM remoting, or RSAT tools. Server Core (no GUI) is the recommended installation type for security and performance.

## Editions and Installation Types

| Version | Edition | Notes |
|---|---|---|
| Windows Server 2019/2022/2025 | Standard | Up to 2 Hyper-V VMs per licence |
| Windows Server 2019/2022/2025 | Datacenter | Unlimited Hyper-V VMs; Storage Spaces Direct, SDN |
| All | Server Core | No GUI; PowerShell remoting / RSAT; smaller attack surface |
| All | Desktop Experience | Full GUI; larger footprint; required for some legacy tools |

## Role Topology

```d2
direction: right

a: "Administrator" {shape: rectangle}
w: "Windows Server" {shape: rectangle}
ad: "Active Directory\nDomain Services" {shape: rectangle}
n: "DNS Server" {shape: rectangle}
f: "File server\nSMB, DFS" {shape: rectangle}
i: "Web server (IIS)" {shape: rectangle}
u: "Updates\nWSUS or Azure Update Manager" {shape: rectangle}
s: "Security\nDefender, firewall, auditing" {shape: rectangle}

a -> w: "RDP or PowerShell"
w -> ad
w -> n
w -> f
w -> i
w -> u
w -> s
```

---

## See also

- [Windows Server — Design Standards](../design-standards/)
- [Windows Server — Integrations](../integrations/)
- [Windows Server — Deploy](../../deploy/)
