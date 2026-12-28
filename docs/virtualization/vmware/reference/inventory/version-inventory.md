---
tags:
  - reference
description: "Table for VMware product versions, how to read each version, and what to check before an upgrade."
---
# Version Inventory

<div class="kb-summary">
Keep a list of what runs where. You need it for upgrades, support cases and security alerts.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

i: "Version list"
s: "Still supported?\nend date"
m: "Do they work together?\nInteroperability Matrix"
h: "Is the hardware listed?\nCompatibility Guide"
u: "Upgrade plan"

i -> s -> u
i -> m -> u
i -> h -> u
```

## The table

Copy it, and fill in your own values. **Version and build number both matter.**

| Product | System | Version | Build | Support ends | Checked on |
|---|---|---|---|---|---|
| vCenter | | | | | |
| ESXi | | | | | |
| vSAN | | | | | |
| NSX | | | | | |
| VxRail or Cloud Foundation | | | | | |
| Aria products | | | | | |
| Backup software | | | | | |
| Server firmware | | | | | |

vSphere 8.0 has general support until **11 October 2027** ([KB 459135](https://knowledge.broadcom.com/external/article/459135)). For the others, look at the [Product Lifecycle page](https://support.broadcom.com/) of Broadcom, or of the vendor.

## How to read the versions

With PowerCLI, after `Connect-VIServer`:

```powershell
$global:DefaultVIServers | Select-Object Name, Version, Build
Get-VMHost | Select-Object Name, Parent, Version, Build, Manufacturer, Model |
  Sort-Object Parent, Name | Export-Csv .\esxi-versions.csv -NoTypeInformation
```

| Product | Where |
|---|---|
| vCenter | vSphere Client: select vCenter, then **Summary** |
| ESXi | Host → **Summary**, or `vmware -vl` on the host |
| vSAN | Has the same version as ESXi. The **on-disk format** is separate: **Configure → vSAN → Disk Management** |
| NSX | `get version` in the NSX Manager command line |
| VxRail | The VxRail section of the cluster in the vSphere Client |

Match a build number to a release: [KB 326316](https://knowledge.broadcom.com/external/article/326316/vmware-vcenter-server-versions-and-build.html) for vCenter.

## Look for these problems

- **Hosts in one cluster have different builds.** Finish the update
- **Support ends within a year.** Plan the upgrade now
- **A product isn't on the matrix** with your vCenter version. Don't upgrade yet
- **vSAN on-disk format is old.** Upgrade it after all hosts are done

## Before an upgrade

1. Check all products together in the [Interoperability Matrix](https://interopmatrix.broadcom.com/Interoperability).
2. Check server, controller and network card in the [Compatibility Guide](https://compatibilityguide.broadcom.com/).
3. Check the upgrade path. Some versions need a step in between.
4. On **VxRail** and **Cloud Foundation**, take only the versions from their own bundle. Don't patch parts by hand.

Update the table after every upgrade: [Maintenance Window](../../operations/runbooks/maintenance-window.md).

## See also

- [Management tools](management-tools.md)
- [Host inventory](host-inventory.md)
- [ESXi release notes](../../products/esxi/release-notes.md)
- [vCenter release notes](../../products/vcenter/release-notes.md)
