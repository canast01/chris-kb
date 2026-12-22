---
tags:
  - nutanix
description: "Nutanix AOS release dates, end of maintenance and end of support for 6.1 to 7.6, matching Prism Central and AHV versions, and how to plan an upgrade."
---
# Nutanix — Release Notes

<div class="kb-summary">
Which AOS releases are still supported, when each one ends, and which Prism Central and AHV versions belong together.

*Applies to: Nutanix AOS 6.x and 7.x · AHV*
</div>

!!! danger "All AOS 6.x releases are out of support"
    Support for the last one, 6.10, ended in October 2026. AOS 7.0 ends in December 2026. If you run either, plan the upgrade now.

## AOS versions

Checked on 2026-12-22 against the [Nutanix end-of-life list](https://portal.nutanix.com/page/documents/eol/list?type=aos). The list changes, so check it again before you plan.

| Version | Released | End of maintenance | End of support | Latest seen |
|---|---|---|---|---|
| **7.6** | Jul 2026 | Oct 2027 | Jul 2028 | 7.6.1 ([list](https://portal.nutanix.com/page/documents/eol/list?type=aos)) |
| **7.5** | Dec 2025 | Sep 2027 | Jun 2028 | 7.5.2.6 |
| **7.3** | Jun 2025 | Sep 2026 | Jun 2027 | 7.3.1.18 |
| **7.0** | Dec 2024 | Mar 2026 | Dec 2026 | 7.0.1.15 |
| 6.10 | Oct 2024 | Jan 2026 | Oct 2026 | 6.10.1.14 |
| 6.8 | May 2024 | May 2025 | Aug 2025 | — |
| 6.7 | Aug 2023 | May 2024 | Aug 2024 | — |
| 6.6 | Jan 2023 | Aug 2023 | Nov 2023 | — |
| 6.5 | Jul 2022 | Oct 2024 | Jun 2025 | — |
| 6.1 | Feb 2022 | Jul 2022 | Oct 2022 | — |

- **End of maintenance:** no more regular fixes for that release.
- **End of support:** no more help from Nutanix Support for that release.

## Versions that belong together

| AOS | Prism Central | AHV |
|---|---|---|
| 7.6 | pc.7.6 | 11.2 |
| 7.5 | pc.7.5 | 11.0 |
| 7.3 | pc.7.3 | 10.3 |
| 7.0 | pc.2024.3 | 10.0 |

Prism Central may be newer than the clusters it manages. Upgrade it first.

## Plan an upgrade

```d2
direction: right

a: "Check\nend-of-support date"
b: "Pick the target\nupgrade paths page"
c: "Check hardware,\nbackup and other products"
d: "Prism Central first"
e: "Then the clusters\nAOS, AHV, firmware"
f: "Then services\nFiles, Objects"

a -> b -> c -> d -> e -> f
```

1. Find your current version: `ncli cluster info`, or Prism → **About Nutanix**.
2. Check the path on the [upgrade paths page](https://portal.nutanix.com/page/upgrade-paths). Some versions need a step in between.
3. Check your server model, and your backup and security products, for the target version.
4. Read the release notes of the exact target version on the Nutanix portal.
5. Follow the upgrade steps in [Procedures](../operations/procedures/).

## Other changes to plan for

- **Old APIs:** the releases planned for the second quarter of 2027 are the last ones with the v0.8, v1, v2 and v3 APIs. Move scripts to v4. See the [Nutanix notice](https://download.nutanix.com/misc/LegacyAPI-EOLNotification.pdf).
- **1-click AOS upgrade** is deprecated. AOS 6.8 and later upgrade only through Life Cycle Manager.

## See also

- [Nutanix — Procedures](../operations/procedures/)
- [Nutanix — Design Standards](../architecture/design-standards/)
