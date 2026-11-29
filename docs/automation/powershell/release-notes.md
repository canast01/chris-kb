---
tags:
  - powershell
description: "Version history and release notes for PowerShell."
---
# PowerShell — Release Notes

*Applies to: Windows PowerShell 5.1 · PowerShell 7.6 (LTS) and 7.7*

<div class="kb-summary">
Version history and release notes for PowerShell.
</div>

![Release Notes](../../assets/powershell-release-notes.svg)

## Version History

Release dates and .NET baselines are from the GitHub release tags and Microsoft's
[PowerShell Support Lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle) page (checked 2026-11-26). Microsoft supports only the
latest patch of each release.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 7.7 | 2026-11-10 | PowerShell 7.7.0 (Stable) — built on .NET 11 | End-of-support not yet listed on the lifecycle page. Source: [v7.7.0](https://github.com/PowerShell/PowerShell/releases/tag/v7.7.0) |
| 7.6 LTS | 2026-03-18 | PowerShell 7.6 LTS — .NET 10.0 | Latest patch 7.6.10 (2026-11-10); end of support 2028-11-14. Sources: [v7.6.0](https://github.com/PowerShell/PowerShell/releases/tag/v7.6.0), [lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle) |
| 7.5 | 2025-01-23 | PowerShell 7.5 — .NET 9.0 | End of support 2026-11-10 (last patch 7.5.13, 2026-10-25). Sources: [v7.5.0](https://github.com/PowerShell/PowerShell/releases/tag/v7.5.0), [lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle) |
| 7.4 LTS | 2023-11-16 | PowerShell 7.4 LTS — .NET 8.0 | End of support 2026-11-10 (last patch 7.4.22, 2026-10-25). Sources: [v7.4.0](https://github.com/PowerShell/PowerShell/releases/tag/v7.4.0), [lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle) |
| 7.3 | 2022-11-09 | PowerShell 7.3 — .NET 7.0 | End of support 2024-05-08. Sources: [v7.3.0](https://github.com/PowerShell/PowerShell/releases/tag/v7.3.0), [lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle) |
| 7.2 LTS | 2021-11-08 | PowerShell 7.2 LTS — .NET 6.0 | End of support 2024-11-08. Sources: [v7.2.0](https://github.com/PowerShell/PowerShell/releases/tag/v7.2.0), [lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle) |
| 7.1 | 2020-11-11 | PowerShell 7.1 — .NET 5.0 | End of support 2022-05-08. Sources: [v7.1.0](https://github.com/PowerShell/PowerShell/releases/tag/v7.1.0), [lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle) |
| 7.0 LTS | 2020-03-04 | PowerShell 7.0 LTS — .NET Core 3.1 | End of support 2022-12-03. Sources: [v7.0.0](https://github.com/PowerShell/PowerShell/releases/tag/v7.0.0), [lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle) |
| Windows PowerShell 5.1 | 2016-08 | Windows PowerShell 5.1 — shipped in Windows 10 Anniversary Update, Windows Server 2016, and WMF 5.1 | A Windows component, supported under the Windows lifecycle; deprecated beginning with Windows Server 2028 (preview). Sources: [lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle), [Windows Server deprecations](https://learn.microsoft.com/en-us/windows-server/get-started/removed-deprecated-features-windows-server) |

## Key Terminology

**Major Version**
: A release containing significant new features or architectural changes; may require additional planning and testing.

**Patch Release**
: A targeted fix release that addresses bugs or security issues within a major/minor version.

**EOL (End of Life)**
: Date after which the vendor no longer provides updates, security patches, or technical support.

**Upgrade Path**
: The supported sequence of versions a system must traverse to reach a target version (some versions cannot be skipped).

## Upgrade Path

Review the vendor's official upgrade documentation and compatibility matrix before beginning any version change. Validate that all dependent components (OS, drivers, integration plugins) support the target version. Perform upgrades in a staged approach: dev/test environment first, then production. Capture a snapshot or backup immediately prior to the upgrade window. After the upgrade, run post-validation health checks and confirm all services are operating normally.
