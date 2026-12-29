---
tags:
  - windows
  - operations
description: "Upgrade Windows Server in place or move to a new server, install monthly updates, remove a bad update, and retire an old server."
---
# Windows Server — Install & Upgrade

<div class="kb-summary">
Choose an upgrade path, install monthly updates with a way back, and retire old servers.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
q: "What does the server do?" {shape: diamond}
a: "Build a new one and move over"
b: "Cluster rolling upgrade"
c: "Upgrade in place"
q -> a: "Domain controller"
q -> b: "Cluster node"
q -> c: "Most others, if supported"
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local Administrator, the installation media, and a product key for the new version
- **Changes:** an upgrade restarts the server several times. Agree on a time, and test a restore of the backup first
- **Names:** replace anything in `<angle brackets>` with your own value

To build a server from nothing, see [Initial Deployment](../../deploy/index.md).

## Which Upgrades Are Supported

| From | Straight to 2022 | Straight to 2025 |
|---|---|---|
| 2012 R2 | No | Yes |
| 2016 | Yes | Yes |
| 2019 | Yes | Yes |
| 2022 | — | Yes |

This is for servers that aren't in a cluster. A cluster goes up **one version at a time**.

- **Domain controllers:** Microsoft says not to upgrade them in place. [Replace them](../../active-directory/operations/install-upgrade.md#replace-the-dcs)
- **Roles:** some can't be upgraded in place. Check [Microsoft's list](https://learn.microsoft.com/en-us/windows-server/get-started/upgrade-migrate-roles-features)
- **Applications:** ask each vendor if the new version is supported
- **Azure VMs:** use [Azure's own steps](https://learn.microsoft.com/en-us/azure/virtual-machines/windows-in-place-upgrade) or Windows Update

A new server with the data moved over is often safer than an upgrade. The old one stays ready until you are sure.

## Upgrade in Place

1. Save the details of the server, and copy the files somewhere else:

    ```powershell
    Get-ComputerInfo -Property WindowsBuildLabEx, WindowsEditionID | Out-File computerinfo.txt
    systeminfo.exe | Out-File systeminfo.txt
    ipconfig /all | Out-File ipconfig.txt
    ```

2. Back up the whole server, and test a restore.
3. If it runs virtual machines, move them or shut them down.
4. Open `setup.exe` on the installation media.
5. Choose the edition, then **Keep files, settings, and apps**.
6. Select **Install**, and wait. The server restarts several times.

??? note "Upgrade to 2025 through Windows Update"
    This works from Windows Server 2019 and 2022 with the March 2026 update or later. You must turn it on first:

    ```powershell
    $k = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AllowWindowsServerFeatureUpdate'
    New-Item -Path $k -Force
    New-ItemProperty -Path $k -Name AllowWindowsServerFeatureUpdate -PropertyType DWord -Value 1
    ```

    Then open **Settings > Windows Update**, and select **Download and install**. On Server Core, use option 6 in `SConfig`. You still need a license for the new version.

## Install Monthly Updates

1. Install on test servers first. Wait for the time your team agreed on.
2. Read the known issues for that update on [Windows release health](https://learn.microsoft.com/en-us/windows/release-health/).
3. Check that last night's backup worked.
4. Install, then restart:
    - **With a desktop:** Settings > Windows Update
    - **Server Core:** `SConfig`, option 6
    - **Many servers:** the tool you already use, such as Azure Update Manager, Configuration Manager or WSUS
5. Follow [Verify](#verify).

WSUS still works but gets no new features. See [On its way out](../common-issues/index.md#on-its-way-out).

??? note "Fewer restarts with hotpatch"
    Windows Server 2025 can install some monthly security updates without a restart. You still restart for the main update in January, April, July and October. The server must be connected to Azure Arc and meet the [requirements](https://learn.microsoft.com/en-us/windows-server/get-started/enable-hotpatch-azure-arc-enabled-servers).

## Remove a Bad Update

Find the exact package name, then remove it and restart:

```powershell
Get-WindowsPackage -Online | Where-Object PackageName -like '*RollupFix*' | Sort-Object InstallTime -Descending
Remove-WindowsPackage -Online -PackageName "<package-name>"
```

The server loses that month's security fixes, so plan when to install the fixed update. You can't remove an update after a component cleanup with `/ResetBase`.

## Retire a Server

1. Find out who still uses it. Look at its shares, connections, scheduled tasks and DNS names.
2. Take a last backup, and agree on how long to keep it.
3. Turn it off for a while before you delete anything. This is the easy moment to go back.
4. Remove it from monitoring, backup and update tools.
5. Remove its computer account, DNS records and certificates.
6. Wipe the disks the way your company requires.

## Verify

```powershell
Get-ComputerInfo -Property WindowsProductName, OsBuildNumber, OsLastBootUpTime
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 5
```

1. The version, build and newest update should be the ones you expect.
2. Run the [health check](../health-checks/index.md).
3. Ask the application owner to test the application.

If an upgrade failed, read the logs in `C:\Windows\Panther`, or run Microsoft's [SetupDiag](https://learn.microsoft.com/en-us/windows/deployment/upgrade/setupdiag).

## See also

- [Windows Server — Backup and Restore](../backup-restore/index.md)
- [Windows Server — Known issues](../common-issues/index.md)
- [In-place upgrade (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/get-started/upgrade-in-place)
