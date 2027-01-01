---
description: "VxRail 8.0.x FAQ: cluster sizes, ESA, accounts, passwords, backups and upgrades, from Dell's documentation."
tags:
  - vxrail
  - faq
  - operations

---
# VxRail — FAQ

<div class="kb-summary">
Answers to common VxRail 8.0.x questions from Dell's documentation: cluster sizes, vSAN ESA, the mystic account, password expiry, backups and disconnected upgrades.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## General

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_g: "Dell guide"
n_q -> n_f
n_f -> n_g
```

### How big can a cluster be?

Standard vSAN clusters run from 3 to 64 nodes; dynamic node clusters from 2 to 64.

### Does VxRail support vSAN ESA?

Yes, on 8.0.x, except 8.0.010.

### What is the mystic account?

A basic diagnostic account on VxRail Manager; you log in as mystic and `su` to root for maintenance tasks.

## Operations

### Do default passwords expire?

Most expire after 90 days; change them after deployment. When management accounts expire, VxRail Manager mutes health
monitoring until they're updated.

### How do I upgrade a cluster with no internet access?

Upload the small precheck and metadata files for the Update Advisor Report, then the full bundle.

### What does the VxRail Manager backup need first?

A copy of `recoveryBundle.zip` on the primary datastore.
