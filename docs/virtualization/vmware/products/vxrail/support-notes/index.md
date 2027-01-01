---
description: "VxRail support notes: account, SolVe, key KBs, connectivity and end of life, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Support Notes

<div class="kb-summary">
Notes for working with Dell on VxRail: Dell Support account and linking, SolVe Online for procedures, KB 158231 for passwords, service connectivity, Dell's Vulnerability Response Policy, and VxRail 7.0.x end of life.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page were an unfinished template with empty command tables; it's been rewritten.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Dell Support\naccount"
n_b: "SolVe Online"
n_c: "KBs"
n_d: "SRs"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- See [Vendor Support](../vendor-support/index.md) for the full setup.

## Notes

- Register a Dell Support account (KB 21768 covers access) and link it in VxRail Manager.
- Generate SolVe Online procedures for hardware and other step-by-step tasks.
- KB 158231: VxRail account and password best practices.
- Report security issues under Dell's Vulnerability Response Policy.
- VxRail 7.0.x is end of life.

## Verify

- Account linked and SolVe access works
