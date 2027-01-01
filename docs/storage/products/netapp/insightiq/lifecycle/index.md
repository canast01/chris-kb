---
description: "Dell InsightIQ lifecycle: upgrade paths to 6.4.0 from 6.2 and 6.3, the stepwise path from 6.0.x, and where to find support dates, from Dell's installation guide."
tags:
  - dell
---
# Dell InsightIQ — Lifecycle

<div class="kb-summary">
Upgrade paths for Dell InsightIQ from Dell's 6.4.0 installation guide: direct from 6.2.0 or 6.3.0 to 6.4.0 with 40 GB free, and the stepwise path from 6.0.x and 6.1.0. Support dates come from Dell's support site.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Upgrade Paths

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "6.0.1 / 6.0.2"
n_b: "6.1.0"
n_c: "6.2.0 or 6.3.0"
n_d: "6.4.0"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system. Earlier versions of this page gave a version matrix and support dates we couldn't check; they've been
removed.

| From | Path to 6.4.0 |
|---|---|
| 6.2.0 or 6.3.0 | Direct upgrade. Needs 40 GB free disk space |
| 6.0.1 or 6.0.2 | 6.1.0, then 6.2.0 or 6.3.0, then 6.4.0 |
| 6.1.0 | 6.2.0 or 6.3.0, then 6.4.0 |

## Notes From the Guide

- On InsightIQ Simple, the embedded OS is upgraded as part of the InsightIQ upgrade.
- On InsightIQ Scale, upgrade InsightIQ to 6.4.0 first, then upgrade RHEL if needed, following the guide's steps.
- If you'll use Dell Connectivity Services after upgrading, `/etc/machine-id` must exist.
- Upgrading from 6.3.0 with the AI Assistant installed asks whether to keep it.

## Support Dates

Check Dell Support for InsightIQ end-of-support dates, and the OneFS compatibility table in the installation guide for
your version.
