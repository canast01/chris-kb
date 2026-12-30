---
tags:
  - san
  - release-notes
  - nexus-dashboard
description: "Supported Nexus Dashboard releases, end dates for 3.x, the September 2026 security fixes, and which upgrades are direct."
---
# Cisco Nexus Dashboard — Release Notes

<div class="kb-summary">
Which release to run, what changed, and when support ends.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
a: "3.0, 3.1 or 3.2.1"
b: "3.2.2m"
c: "4.1.1 or 4.2.1"
d: "4.3.1.175 or later" {style.bold: true}
a -> b: "first step"
b -> d: "direct"
c -> d: "direct"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.


!!! danger "Everything before 4.3.1.175 has critical security holes"
    On 16 September 2026, Cisco published six groups of flaws, some rated **9.9 out of 10**. One needs no login. **4.2 and older get no fix: you must upgrade.** The first fixed release is **4.3.1.175**, and there's no other way to fix them. Cisco knew of no attacks on that day. See [Cisco's advisory](https://sec.cloudapps.cisco.com/security/center/content/CiscoSecurityAdvisory/cisco-sa-hardening-ndw1-psFvnrg).

## Releases

| Version | Date | What to know | Source |
|---|---|---|---|
| **4.3.1.175** | 2026-08-22 | Fixes the September 2026 flaws. Supports ESXi 9.0.2. MDS passwords can come from CyberArk | [Release notes](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/release-notes/cisco-nexus-dashboard-release-notes-431.html) |
| 4.2.1 | Notes updated 2026-03-12 | Adds sign-in with Microsoft Entra ID, and tenant domains. **Has the September 2026 flaws** | [Release notes](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/release-notes/cisco-nexus-dashboard-release-notes-421.html) |
| 4.1.1 | Guides from August 2025 | The first release where everything is one product. **Has the September 2026 flaws** | [Release notes](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/release-notes/cisco-nexus-dashboard-release-notes-411.html) |

Cisco updated the 4.3.1 notes on 10 December 2026, so read them again before you upgrade.

## End Dates for 3.0, 3.1 and 3.2

| Event | Date |
|---|---|
| Last day to order | 29 January 2027 |
| Last day for software fixes | 29 January 2028 |
| Last day of support | **31 January 2028** |

[Cisco's notice](https://www.cisco.com/c/en/us/products/collateral/data-center-analytics/nexus-dashboard/nexus-dashboard-v3-1i-1f-1n-2m-eol.html) names 4.2 as the version to move to. The security advisory came later, and 4.2 isn't fixed. **Go to 4.3.1.175 or newer.**

## What Changed in 4.x

- **One product.** Before 4.1.1, you installed Fabric Controller (NDFC), Insights (NDI) and Orchestrator (NDO) separately. Now they come together, with one menu
- **Stricter certificates.** From 4.1.1, a certificate that worked on 3.2 can be refused. See [Encryption](security/encryption.md#certificates)
- **Update groups replace image policies** from 4.2.1. Old scripts that use image policies stop working
- **Clusters with 5 virtual app nodes** can be upgraded to 4.3.1, but not newly installed

## See also

- [Install and Upgrade](operations/install-upgrade.md)
- [Known Issues](troubleshooting/known-issues.md)
