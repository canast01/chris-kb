---
tags:
  - cisco
  - san
  - dcnm
  - security
description: "Cisco DCNM security: sign-in, access control, encryption and a hardening checklist."
---
# Cisco DCNM — Security

<div class="kb-summary">
DCNM gets no more security fixes. Close it off, and move away from it.

*Applies to: Cisco DCNM 11.x (no longer supported)*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Directory, local accounts and sessions.</span>
</a>

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>Roles, and who may change what.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>Certificates and connections.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Checklist for the time until you move.</span>
</a>

</div>

## Until you have moved

!!! danger "DCNM is no longer supported"
    Cisco's support ended on **30 April 2026** ([Cisco's notice](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html)). There are no more security fixes. Its successor runs on [Nexus Dashboard](../../nexus-dashboard/index.md). Use these pages only until you have moved.

- [ ] Only the management network can reach it, and **never** the internet
- [ ] Only the people who need it still have an account
- [ ] Its passwords for the switches are used **nowhere else**
- [ ] The move has a date and an owner

After the move, turn DCNM off, and change the passwords that it knew.
