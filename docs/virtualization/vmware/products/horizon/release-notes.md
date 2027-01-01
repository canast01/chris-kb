---
description: "Horizon 8 releases: year-month naming, recent versions and where Omnissa publishes release notes."
tags:
  - horizon
  - vmware

---
# Horizon — Release Notes

<div class="kb-summary">
Omnissa Horizon 8 release naming and where to find release notes: releases are named by year and month (for example 2412, 2503, 2512, 2603); Omnissa publishes notes and the administration guide per release.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Releases

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "2412"
n_b: "2503"
n_c: "2512"
n_d: "2603"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Release | Notes from Omnissa's documents | Source |
|---|---|---|
| 2603 | Administration guide version these pages use | [Administration guide 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) |
| 2512 | Extra-large Unified Access Gateway size (up to 4,000 sessions) | [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) |
| 2503 | Connection Server health page under Monitor > Infrastructure; directory partition renamed to Omnissa naming | [Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/) |
| 2412 | Has its own upgrade topic ("Upgrading to Horizon 2412 and later") | Same guide |

Check the Product Interoperability Matrix for supported upgrade paths before upgrading.
