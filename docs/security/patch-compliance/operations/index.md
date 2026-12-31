---
tags:
  - operations
  - security
description: "Find missing updates on Windows and Linux, test and approve them in WSUS or Configuration Manager, install, undo a bad update, and handle exceptions."
---
# Patch Compliance — Procedures

<div class="kb-summary">
How to find missing updates, install them safely, undo a bad one, and deal with servers you can't patch.

*Applies to: Windows Server 2016 and later, WSUS, Microsoft Configuration Manager (current branch), Red Hat Enterprise Linux 8 and 9, and Ubuntu LTS*
</div>

## Before you begin

- **Change window:** most updates restart the server or its services. Use an approved change window
- **Way back:** have a tested backup. Check it before you start, not after something breaks
- **Clusters:** patch one node at a time, and check that the cluster is healthy before the next one
- **Snapshots:** don't rely on a VM snapshot for domain controllers or clustered databases. Follow the product's own guide

## The Order of Work

```d2
direction: down
a: "Find missing updates"
b: "Test group"
c: "Works after the restart?" {shape: diamond}
d: "Production, group by group"
e: "Undo it, and record an exception"
f: "Check again and keep the report"
a -> b
b -> c
c -> d: yes
c -> e: no
d -> f
```

## Find Missing Updates

These commands only read.

**One Windows server:**

```powershell
$searcher = (New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher()
$searcher.Search("IsInstalled=0 and Type='Software'").Updates | Select-Object Title, MsrcSeverity
```

It asks the update source that the server is set to use. With WSUS, that means it can't see updates your WSUS server doesn't have.

**All servers in WSUS,** on the WSUS server:

```powershell
$wsus = Get-WsusServer
Get-WsusComputer -UpdateServer $wsus -IncludedInstallationStates NotInstalled, Failed, InstalledPendingReboot |
  Select-Object FullDomainName, RequestedTargetGroupName, LastSyncTime

# Servers that haven't been in contact for 7 days
Get-WsusComputer -UpdateServer $wsus -ToLastSyncTime (Get-Date).AddDays(-7) |
  Select-Object FullDomainName, LastSyncTime
```

**Configuration Manager:** go to **Monitoring > Overview > Security > Software Updates Dashboard**. For a report, use **Compliance 1 - Overall compliance** under **Software Updates - A Compliance**.

**Red Hat Enterprise Linux:**

```bash
sudo dnf updateinfo list updates security
# Does it need a restart?
sudo dnf needs-restarting -r
```

**Ubuntu:**

```bash
sudo apt update
apt list --upgradable
pro security-status
# Does it need a restart?
pro system reboot-required
```

## Test First

1. Choose test servers that are like production: the same Windows or Linux version, and the same applications.
2. Read the update's page for **known issues**. Look at your application vendor's page too.
3. Install, restart, and test the **application**, not only the sign-in.
4. Look for new errors:

```powershell
Get-WinEvent -FilterHashtable @{ LogName='System','Application'; Level=1,2; StartTime=(Get-Date).AddDays(-1) } |
  Select-Object TimeCreated, ProviderName, Id, Message -First 30
```

5. Wait as long as your policy says. For a serious problem that is already being used in attacks, that can be hours instead of days.

## Approve and Install

### WSUS

1. In the WSUS console, go to **Updates > All Updates**.
2. Right-click the update and choose **Approve**.
3. Select the computer group, for example *Test Servers*, and choose **Approved for Install**.
4. Do you want a fixed time? Open the same menu and choose **Deadline**.
5. After the test, approve it for the production group.

!!! danger "A deadline can restart servers"
    At the deadline, the update is installed whatever the server's own settings say. A deadline **in the past** means "as soon as the server makes contact". Check the date, the time and the group twice.

PowerShell can approve too, but it **can't set a deadline**. Look at the list first:

```powershell
$updates = Get-WsusUpdate -Classification Security -Approval Unapproved -Status FailedOrNeeded
$updates | Select-Object UpdateId, @{n='Title'; e={ $_.Update.Title }}

# Shows what would happen. Remove -WhatIf when the list is right
$updates | Approve-WsusUpdate -Action Install -TargetGroupName 'Test Servers' -WhatIf
```

### Configuration Manager

1. Check that the production collection has a **maintenance window**. Without one, servers install and restart when the deadline comes.
2. Go to **Software Library > Software Updates > All Software Updates**, select the updates, and choose **Create Phased Deployment**.
3. Choose the test collection first and production second.
4. Under **Monitoring > Deployments**, follow the result.

### Linux

```bash
# Red Hat: only security updates
sudo dnf update --security

# Red Hat: only one advisory
sudo dnf update --advisory=<RHSA-number>

# Ubuntu: show what the automatic security updates would install, without installing
sudo unattended-upgrade --dry-run -v
```

Read the list of packages before you confirm. Then restart in the change window if it's needed.

## When an Update Fails

1. Is there enough free disk space, and is a restart waiting?
2. On the server itself, make a readable log:

```powershell
Get-WindowsUpdateLog -LogPath C:\Temp\WindowsUpdate.log
```

This command has no option for another computer. Run it on the server that has the problem.

3. Search Microsoft's site for the error code.
4. In Configuration Manager, the report **Troubleshooting 2 - Deployment errors** shows which errors are common.
5. On Linux, look at `sudo dnf history` or `/var/log/unattended-upgrades/`.

## Undo a Bad Update

**Windows.** Removing an update also removes its security fixes, so protect the server in another way until there is a new one.

```powershell
# 1. Find the exact package name
Get-WindowsPackage -Online | Where-Object PackageName -like '*RollupFix*' |
  Select-Object PackageName, PackageState, InstallTime

# 2. Remove it. This needs a restart
Remove-WindowsPackage -Online -PackageName '<package name from step 1>'
```

`wusa /uninstall` often fails for monthly updates. They're packed together with the servicing stack update, which can't be removed.

**Linux.** If a new kernel is the problem, restart and choose the older one in the boot menu. For other packages, `sudo dnf history undo <number>` can work, but not always for core packages. A backup is the safer way back.

## A Server You Can't Patch

1. Write down the server, the update, the reason and who owns the risk.
2. Lower the risk: close the port, limit who can connect, turn off the feature, or watch it more closely.
3. Get approval, with an **end date**.
4. Before that date, patch it or ask again.

!!! warning "Don't cut off a server just because a date has passed"
    First find out what depends on it, and agree it with the service owner. The exception to this is a real attack. Then follow [Incident Handling](../../incident-handling/index.md).

## An Attack Is Known, but There Is No Update

1. Do you have the product, in an affected version? Check the inventory, not your memory.
2. Follow the **vendor's** advice for the time until the update comes. Test it first, because it can turn off features.
3. Start with the systems that can be reached from the internet.
4. Look for signs that you were already attacked. The vendor or CISA often lists what to look for.
5. When the update comes, install it as an emergency change, and check whether the temporary fix must be undone.

## Keep Evidence

- The report from the patch tool, with its date
- The change records and exceptions, with approvals
- The number of servers in the report **and** in the inventory

`Get-HotFix` isn't enough as proof. It doesn't show updates installed by Windows Installer or those for other Microsoft products.

## Verify

- [ ] The update shows as installed, and no restart is waiting
- [ ] The application works, and monitoring is green
- [ ] No server is missing from the report
- [ ] Every server without the update has an approved exception

## See also

- [Patch Compliance](../index.md)
- [Patch Compliance FAQ](faq.md)
- [Vulnerability Management Procedures](../../vulnerability-management/operations/index.md)
- [Microsoft: WSUS updates operations](https://learn.microsoft.com/windows-server/administration/windows-server-update-services/manage/updates-operations)
- [Red Hat: security updates on RHEL 9](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/managing_and_monitoring_security_updates/index)
