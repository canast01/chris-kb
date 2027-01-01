---
description: "VxRail upgrade bundles: connected and disconnected clusters, Update Advisor Report files and full bundles, from Dell's documentation."
tags:
  - vxrail
---
# VxRail — Bundle Management

<div class="kb-summary">
Handling VxRail upgrade bundles: connected clusters get bundle information and prechecks automatically; disconnected clusters first upload two small files (prechecks and target metadata) for the Update Advisor Report, then the full bundle downloaded from Dell Support.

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
n_a: "Connected:\nautomatic"
n_r: "Update Advisor\nReport"
n_b: "Disconnected:\n2 small files"
n_f: "Full bundle"
n_u: "Upgrade"
n_a -> n_r
n_b -> n_r
n_r -> n_f
n_f -> n_u
```

- Back up VxRail Manager first; after the upgrade, replace the recovery bundle (`recoveryBundle.zip`) on the datastore.

## Connected Clusters

VxRail Manager retrieves the bundle information and runs prechecks every 24 hours against the target.

## Disconnected Clusters

1. From Dell Support, download the latest prechecks file and the target bundle's metadata file.
2. Upload them in the local update workflow to generate the Update Advisor Report.
3. When the cluster is ready, download the full upgrade bundle and upload it.

## Verify

- The Update Advisor Report shows the target version and readiness
