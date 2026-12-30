---
tags:
  - commvault
  - release-notes
search:
  boost: 1.5
description: "Supported Commvault releases with dates and end of support, which one to choose, and what changed in 11.44."
---
# Commvault — Release Notes

<div class="kb-summary">
Which releases are supported, until when, and which one to take.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
i: "Innovation\nnew every month"
l: "LTS\nonce a year"
s: "STS\nwhen needed"
p: "Production"
l -> p: "our choice"
i -> p: "if you need\na new function"
s -> p: "if LTS is\ntoo old for you"
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.


## Supported Releases

| Version | Type | Released | Newest maintenance release | Support ends |
|---|---|---|---|---|
| [11.46](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) | Innovation | 2026-07-15 | 11.46.60 | With the next monthly versions |
| [11.45](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) | Standard-term (STS) | 2026-12-15 | See the release page | 2027-12-15 |
| [**11.44**](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) | **Long-term (LTS)** | 2026-06-15 | 11.44.37 | **2028-12-15** |
| [11.40](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) | Long-term (LTS) | 2025-06-15 | 11.40.88 | 2027-12-15 |
| [11.36](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) | Long-term (LTS) | 2024-08-15 | 11.36.134 | **2027-06-15** |

Read on 29 December 2026. New maintenance releases come often, so look at [Commvault's release page](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) before you plan.

## Which One?

- **Most companies: 11.44.** It has the longest support. Commvault advises everybody on 11.42 or older to move there
- **11.46** if you need a new function now, and can upgrade often
- **11.45** if 11.44 lacks something, and monthly upgrades are too much. You get one year of security fixes and serious fixes
- **You need Common Criteria?** Commvault's release page names 11.42 for this

Install a new maintenance release within two weeks. That's Commvault's advice too.

## No Longer Supported

| Version | Support ended |
|---|---|
| [11.32](https://documentation.commvault.com/11.44/software/deprecated_releases.html) | 2026-06-15 |
| [11.28 and 11.20](https://documentation.commvault.com/11.44/software/deprecated_releases.html) | 2025-06-15 |
| [11.34](https://documentation.commvault.com/11.44/software/deprecated_releases.html) | 2024-12-15 |
| [11.24](https://documentation.commvault.com/11.44/software/deprecated_releases.html) | 2024-06-15 |
| [11.30](https://documentation.commvault.com/11.44/software/deprecated_releases.html) | 2023-12-15 |
| [11.26](https://documentation.commvault.com/11.44/software/deprecated_releases.html) | 2022-12-15 |

On such a release, support asks you to upgrade first.

## What Changes With 11.40 and 11.44

- **New main servers run on Linux.** Installing a new CommServe, Web Server or Command Center on Windows is [deprecated](https://documentation.commvault.com/11.44/software/deprecation_notice_for_commvault_control_plane_installations_on_windows.html). A Windows server that you already have can still be upgraded
- **Clients on 11.24 or older can't talk to a CommServe on 11.40 or newer.** [Upgrade them first](operations/install-upgrade/index.md)
- **The processor needs AVX**, from 11.40 on. Old virtual machine settings can hide it
- **The old DR Tool is replaced** by the [CommServe Recovery Assistant](https://documentation.commvault.com/11.44/software/deprecation_notice_for_commserve_disaster_recovery_tool_dr_tool.html)
- **New Linux installations use new folders:** programs in `/opt/commvault`, data in `/var/opt/commvault`

All news: [What's new in 11.44](https://documentation.commvault.com/11.44/software/newsletter_for_new_features_in_long_term_support_release_11_44.html). Security notices: [Commvault security advisories](https://documentation.commvault.com/securityadvisories/).
