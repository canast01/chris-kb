---
description: "VxRail 8.0.x escalation: what to gather, serial numbers, log bundles and Dell service requests, from Dell's documentation."
tags:
  - troubleshooting
  - vmware
  - vxrail
search:
  boost: 1.5

---
# VxRail — Escalation

<div class="kb-summary">
Escalating VxRail problems to Dell: have the serial number from VxRail Manager, the VxRail version, the symptoms and a log bundle; open a service request with a Dell Support account linked to VxRail Manager; procedures are in SolVe Online.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used API paths and tools that aren't in Dell's documents; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Serial number,\nversion"
n_b: "Log bundle"
n_c: "Dell SR"
n_a -> n_b
n_b -> n_c
```

## Gather

- VxRail serial number (in VxRail Manager, or on the node) and VxRail version
- What happened and when, with alerts or task errors
- A log bundle ([Diagnostics](diagnostics.md)); the Update Advisor Report for upgrade problems

## Open the Request

Use a Dell Support account (link it to VxRail Manager under VxRail > Support). Dell's SolVe Online has the step-by-step
procedures support may ask you to follow.

---

## See also

- [VxRail — Diagnostics](../diagnostics/)
- [VxRail — Common Issues](../common-issues/)
