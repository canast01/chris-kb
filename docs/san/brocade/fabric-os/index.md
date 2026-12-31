---
tags:
  - brocade
  - san
  - fabric-os
search:
  boost: 1.5
description: "Brocade Fabric OS: how it works, deploy, operations, security, troubleshooting, and which switch has how many ports."
---
# Brocade Fabric OS

<div class="kb-summary">
The system that runs on Brocade Fibre Channel switches.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How a fabric works, ports and design.</span>
</a>

<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>Prepare, install and first setup.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Checks, zoning, firmware and commands.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Sign-in, roles, encryption and hardening.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Find the fault, and call support.</span>
</a>

<a class="kb-card" href="learning-path/">
  <strong>Learning Path</strong>
  <span>Where to start, in the right order.</span>
</a>

<a class="kb-card" href="release-notes/">
  <strong>Release Notes</strong>
  <span>What changed in each version.</span>
</a>

</div>

## Models

| Model | Kind | Most ports | Generation |
|---|---|---|---|
| G610 | Switch | 24 at 32G | 6 |
| G620 | Switch | 64 at 32G | 6 |
| G630 | Switch | 128 at 32G | 6 |
| G720 | Switch | 64 at 64G | 7 |
| G730 | Switch | **128** at 64G | 7 |
| X7-4 | Director, 4 slots | 192 at 64G, or 256 at 32G | 7 |
| X7-8 | Director, 8 slots | 384 at 64G, or 512 at 32G | 7 |
| G820, X8-4, X8-8 | Switch and directors | Newest generation. See Broadcom | 8 |

Many switches are sold with fewer ports turned on. **A license opens the others.**

## Do updates stop the traffic?

- **Directors** have two control processors, and update one after the other
- **Fixed switches can also update without stopping traffic.** They restart only their software. Broadcom's guide calls this a *non-disruptive* boot
- A jump over several versions can need a normal restart. Read the release notes first

Either way: **one fabric at a time,** and check that every server has its paths through the other one first.

Sources: [Gen 7 FAQ](https://docs.broadcom.com/doc/Gen7-Switch-FAQ), [model list](https://docs.broadcom.com/doc/netapp-and-brocade-product-quick-reference-guide), [firmwareDownload](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/firmwareDownload_922.html).
