---
description: "VxRail vendor support: Dell Support account, service connectivity, SolVe Online, serial numbers and log bundles, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Vendor Support

<div class="kb-summary">
Working with Dell support for VxRail: register a Dell Support account and link it to VxRail Manager, keep service connectivity on, find the serial number in VxRail Manager, use SolVe Online for procedures, and attach log bundles to service requests.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Overview

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used commands and API paths that aren't in Dell's documents; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Dell Support\naccount"
n_b: "Link in\nVxRail Manager"
n_c: "Service connectivity"
n_d: "SRs, updates"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Setup

- Register a Dell Support account and link it in **VxRail > Support**, so VxRail Manager can reach resources without
  separate sign-ins (KB 21768 covers account access).
- Turn on service connectivity: direct to Dell, or through secure connect gateway.

## When You Need Help

- Serial number: in VxRail Manager, or on the node.
- Procedures: SolVe Online.
- Diagnostics: a log bundle ([Diagnostics](../troubleshooting/diagnostics.md)).
- Security issues: Dell's Vulnerability Response Policy.

VxRail 7.0.x is end of life.
