---
tags:
  - architecture
  - security
  - cyberark
description: "CyberArk architecture: the Vault, PVWA, CPM and PSM, how they connect, design standards, integrations and ports."
---
# CyberArk — Architecture

<div class="kb-summary">
The parts of CyberArk, how they connect, and how to plan them.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>What each part does, and what happens if it fails.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Safes, names, rules and the number of servers.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Active Directory, MFA, SIEM, Ansible and others.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Firewall ports for every part.</span>
</a>

</div>

## How the parts connect

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
p: "Person"
w: "PVWA\n(website and API)"
s: "PSM\n(opens and records\nsessions)"
c: "CPM\n(changes\npasswords)"
v: "Vault"
t: "Your systems"
p -> w
p -> s
w -> v
s -> v
c -> v
s -> t
c -> t
```

- PVWA, PSM and CPM all talk to the Vault on **TCP 1858**. Nothing else may reach it.
- People never connect to the Vault, and with the PSM they never see the password.

## How many servers

| Part | Start with | Why |
|---|---|---|
| Vault | 1, plus **1 DR Vault at another site** | Without the Vault, nobody gets a password |
| PVWA | 2 behind a load balancer | One can fail or be updated |
| PSM | 2 or more behind a load balancer | One can fail. The number depends on sessions at the same time |
| CPM | 1 for each network area | If it stops, people can still work |
| PSM for SSH | 2, if you use it | One can fail |

Ask the vendor for the size of each server. It depends on your accounts and sessions.
