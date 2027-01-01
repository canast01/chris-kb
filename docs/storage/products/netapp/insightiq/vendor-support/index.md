---
description: "Dell InsightIQ vendor support: logs and details to collect and opening a Dell Support case, based on Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — Vendor Support

<div class="kb-summary">
Getting help from Dell for InsightIQ: what to collect (log_collection.sh output, version, deployment type and cluster details) and opening a case on Dell Support.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Before You Open a Case

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Collect logs\nand details"
n_b: "Open case"
n_c: "Dell Support"
n_a -> n_b
n_b -> n_c
```
Collect:

- The InsightIQ version, and whether it's Simple or Scale
- The output of `log_collection.sh` from `/usr/share/storagemonitoring/scripts`
- For upgrades, `showupg --status` and the upgrade log
- The OneFS versions of the monitored clusters
- When the problem started and what changed

## Open the Case

Open it on [Dell Support](https://www.dell.com/support/home) with the details above and the business impact. Earlier
versions of this page gave support tiers and response times we couldn't check; they've been removed.
