---
tags:
  - architecture
  - windows
description: "Windows Server architecture: editions, Server Core or Desktop Experience, integrations, design standards and ports."
---
# Windows Server — Architecture

<div class="kb-summary">
How Windows Server is built, which edition and installation type to choose, and what it connects to.

*Applies to: Windows Server 2019 / 2022 / 2025*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Editions, installation types and server roles.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Domain and DNS, monitoring and backup agents, iSCSI and Fibre Channel.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Build baseline, Group Policy, names, time, updates and local accounts.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Firewall ports to manage, update, monitor and back up a server.</span>
</a>

</div>

## Choose an edition

| | Standard | Datacenter |
|---|---|---|
| Windows virtual machines covered, when all the host's cores are licensed | 2 | Unlimited |
| Storage Spaces Direct | No | Yes |
| Network Controller (software-defined networking) | No | Yes |
| Hyper-V, failover clustering, Active Directory, file server | Yes | Yes |

You can license the same host again with Standard to cover two more virtual machines. With many on one host, Datacenter can cost less. Check your own agreement.

## Choose an installation type

| | Server Core | Desktop Experience |
|---|---|---|
| Desktop | No. You use PowerShell, `SConfig` and remote tools | Yes |
| Choose it when | Microsoft's recommendation, unless you need the desktop | An app or a tool on the server needs it |

**You can't switch between them later.** You must install Windows again. Check that your app, backup and monitoring agents support Server Core first.

Sources: [compare editions](https://learn.microsoft.com/en-us/windows-server/get-started/editions-comparison),
[Server Core or Desktop Experience](https://learn.microsoft.com/en-us/windows-server/get-started/install-options-server-core-desktop-experience),
[licensing](https://www.microsoft.com/en-us/windows-server/pricing)
