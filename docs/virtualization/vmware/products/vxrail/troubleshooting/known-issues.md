---
description: "VxRail 8.0.x known issues: examples from Dell's release notes and where to check for your version."
tags:
  - troubleshooting
  - vxrail
  - dell
  - vmware
  - known-issues

---
# VxRail — Known Issues

<div class="kb-summary">
Examples of known and fixed VxRail 8.0.x issues from Dell's release notes, such as upgrade paths blocked with vLCM, iDRAC user names with spaces breaking upgrades, and node addition failures; check the release notes for your exact version.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Issues

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Check Dell's release notes for your exact version; these are examples.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_e: "Issue ID"
n_t: "Release notes"
n_f: "Fixed in version"
n_e -> n_t
n_t -> n_f
```

| Issue | Summary | Status |
|---|---|---|
| VXP-89240 | LCM upgrade from 7.0.540/7.0.541 to 8.0.330 with vLCM enabled not possible | Known in 8.0.330 |
| VXP-88950 | Upgrade to 8.0.320 fails if an extra iDRAC user has a space in its name | Fixed in 8.0.330 |
| VXP-89144 | Third-party VIBs removed without warning after an upgrade on a vLCM cluster | Fixed in 8.0.330 |
| VXP-89127 | VxRail Manager boots into emergency mode after 8.0.320 | Fixed in 8.0.330 |
| VXP-89080 | Node addition fails: failed to get disk information | Fixed in 8.0.330 |
| VXP-88972 | Node addition fails with node_nics_validation timeout | Fixed in 8.0.330 |

---

## See also

- [Dell VxRail — Common Issues](../common-issues/)
- [VMware vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
- [VMware vSAN — Known Issues](../../vsan/troubleshooting/known-issues.md)
