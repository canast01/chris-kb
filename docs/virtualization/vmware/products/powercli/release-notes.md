---
tags:
  - powercli
  - vmware
description: "Where to find official VCF PowerCLI versions, release information and compatibility."
---
# VMware PowerCLI — Release Notes

<div class="kb-summary">
Where to find official VCF PowerCLI versions, release information and compatibility.

*Applies to: VCF PowerCLI 9.1*
</div>
![Release Notes](../../../../assets/powercli-release-notes.svg)

## Version History

| Version | What to know | Source |
|---|---|---|
| VCF PowerCLI 9.1.2 | The compatibility matrix covers this version. It needs PowerShell 7.0.13 or later | [Compatibility matrix](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-powercli-compatibility-matrix.html) |
| VMware PowerCLI 13.3 and earlier | The older `VMware.PowerCLI` product | [Migration steps](https://developer.broadcom.com/powercli/installation-guide) |

The old table had wrong or unconfirmed dates and features, so it was removed.

## Key Terminology

**VCF PowerCLI**
: The new name for VMware PowerCLI. Its main module is `VCF.PowerCLI`.

**Deprecated**
: Still available for now, but being phased out. Windows PowerShell 5.1 is deprecated.

## Upgrade Path

Follow the [update steps](operations/install-upgrade.md#move-from-vmwarepowercli). Test your
scripts first, because some commands have moved.

---

## See also

- [PowerCLI — Install & Upgrade](operations/install-upgrade.md)
- [PowerCLI — Known Issues](troubleshooting/known-issues.md)
