---
description: "VxRail RASR: what it is, when it's used and where Dell publishes the procedure."
tags:
  - vxrail

---
# VxRail — Rapid Appliance Self Recovery (RASR)

<div class="kb-summary">
RASR (Rapid Appliance Self Recovery) reinstalls a VxRail node from a factory image; Dell provides RASR image bundles per release and publishes the procedure in SolVe Online, so follow that procedure, usually with Dell support.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Overview

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page had a step-by-step procedure we couldn't check against Dell's documents; it's
been removed. Use Dell's SolVe Online procedure for your exact version.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Node needs\nreimage"
n_b: "Dell SR"
n_c: "SolVe RASR\nprocedure"
n_d: "Add node back"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## What We Know from Dell's Documents

- Dell ships RASR image bundles with releases; the 8.0.x release notes mention a single factory install, RASR and NIM
  image bundle for VD45xC compute nodes covering vSAN OSA and ESA.
- Release notes list RASR-related fixes (for example VXP-64433, VXP-87065), so check them for your version.

## Before Using RASR

- Open a Dell service request.
- Make sure cluster health and capacity allow the node to be out of the cluster.
- Back up VxRail Manager and vCenter.
