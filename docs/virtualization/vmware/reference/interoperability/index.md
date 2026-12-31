---
tags:
  - compatibility
  - interoperability
  - reference
  - vmware
search:
  boost: 1.5
description: "How to check that VMware versions work together: the matrix, the version list of VCF 5.2.5 and 9.1.2, and the rules that stop most mistakes."
---
# VMware Compatibility

<div class="kb-summary">
Do these versions work together? How to find out in five minutes.

*Applies to: vSphere 8 and 9, NSX 4 and 9, VCF 5.2 and 9.1*
</div>

## Before you begin

Write down the **exact build** of vCenter, ESXi, NSX and your other products. "Version 8" is not enough.

```powershell
Connect-VIServer <vcenter>
$global:DefaultVIServer | Select-Object Name, Version, Build
Get-VMHost | Group-Object Version, Build | Select-Object Name, Count
```

## Check it

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Exact versions\nwritten down"
b: "VCF or VxRail?"
c: "Take the versions\nfrom the release"
d: "Check each pair\nin the matrix"
e: "Check hardware\nand backup"
a -> b
b -> c: "yes"
b -> d: "no"
c -> e
d -> e
```

| What | Where |
|---|---|
| VMware products with each other | [Interoperability Matrix](https://interopmatrix.broadcom.com/) |
| From one version to the next | The same page, tab *Upgrade Path* |
| Servers, cards, vSAN disks | [Compatibility Guide](https://compatibilityguide.broadcom.com/) |

There's no big table of versions here on purpose. It would be old after the next patch.

## Rules that stop most mistakes

| Rule | Why |
|---|---|
| vCenter is the same version as the hosts, or newer | An older vCenter can't manage newer hosts |
| vSAN has the version of the host | It's part of ESX. You can't choose it |
| Both sites fit together | Site recovery needs matching versions on **both** sides |
| VCF: only versions from its list | Other mixes are not tested |
| Backup first | It must support the **new** version before you start |
| New version must be newer **by date** | [See the example](../lifecycle/index.md#upgrade-paths) |

## Version lists of VCF

| | VCF 5.2.5 | VCF 9.1.2 |
|---|---|---|
| Date | November 19, 2026 | November 24, 2026 |
| vCenter | 8.0 Update 3m | 9.1.2.0 |
| ESXi / ESX | 8.0 Update 3m | 9.1.2.0 |
| vSAN | In ESXi | 9.1.2.0 |
| NSX | 4.2.5 | 9.1.2.0 |
| Operations and automation | Aria Suite Lifecycle 8.18.0 Patch 10 | VCF Operations and VCF Automation 9.1.2.0 |

There can be newer patches for single parts. The release notes show them.

Sources: [VCF 5.2.5](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-5-2-and-earlier/5-2/vcf-release-notes/vmware-cloud-foundation-525-release-notes.html), [VCF 9.1.2](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/release-notes/vmware-cloud-foundation-9-1-2-0-release-notes.html). Read on December 31, 2026.

## See also

- [Versions and end dates](../lifecycle/index.md)
- [Full compatibility check before an upgrade](../upgrade-readiness/compatibility-review.md)
