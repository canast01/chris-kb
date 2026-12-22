---
tags:
  - azure
  - compute
description: "Azure Update Manager: the right patch setting, a monthly schedule in groups, install one update now, check the result, and why a schedule does nothing."
---
# Patching

<div class="kb-summary">
Azure Update Manager installs updates on Windows and Linux on a schedule. You choose when, on which servers, and whether they may restart.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

s: "Schedule:\nSaturday 22:00"
t: "Test servers\nweek 1"
p1: "Production A\nweek 2"
p2: "Production B\nweek 2, later"

s -> t -> p1 -> p2
```

## The right setting

A schedule works only if the VM has the setting **Customer Managed Schedules**. Otherwise **nothing happens**, or Azure installs updates when it likes.

| Setting | Who decides when |
|---|---|
| **Customer Managed Schedules** | You, with a schedule |
| Azure Managed - Safe Deployment | Azure, every month outside busy hours |
| Windows Automatic Updates | Windows |
| Image Default | Linux itself |
| Manual updates | Nobody. You do it by hand |

In the portal: **Azure Update Manager** → **Settings** → **Update settings**. For all servers at once there's a policy: "Set prerequisite for Scheduling recurring updates on Azure virtual machines."

```bash
# Linux
az vm update --resource-group <rg> --name <vm> \
  --set osProfile.linuxConfiguration.patchSettings.patchMode=AutomaticByPlatform \
        osProfile.linuxConfiguration.patchSettings.automaticByPlatformSettings.bypassPlatformSafetyChecksOnUserSchedule=true
```

For Windows, write `windowsConfiguration` instead of `linuxConfiguration`. With this setting and **without** a schedule, no updates are installed.

## What's missing?

```bash
az vm assess-patches --resource-group <rg> --name <vm>
```

Turn on **Periodic assessment**. Then Azure looks every 24 hours. All servers together, in **Resource Graph Explorer**:

```kusto
patchassessmentresources
| where type has "/patchassessmentresults" and type !has "softwarepatches"
| extend n = properties.availablePatchCountByClassification
| project vm = split(id, "/")[8], os = properties.osType, checked = properties.lastModifiedDateTime,
          critical = toint(n.critical), security = toint(n.security), restart = properties.rebootPending
| order by critical desc, security desc
```

## Make a schedule

In the portal: **Azure Update Manager** → **Schedule updates**. Think about this first:

1. **Groups.** Test servers first, production a week later. Never all servers of a cluster at the same time.
2. **Which servers?** With a *dynamic scope*, Azure takes all servers with a tag, for example `patch=group-a`. New servers are then included by themselves.
3. **How long?** At most 3 hours 55 minutes. If time runs out, no further updates start.
4. **Restart:** "If required" is right for most. With "Never", many updates aren't active.
5. **Which updates?** At least critical and security updates.

The same with commands:

```bash
az maintenance configuration create --resource-group <rg> --resource-name patch-group-a --location <region> \
  --maintenance-scope InGuestPatch --extension-properties InGuestPatchMode=User \
  --maintenance-window-start-date-time "2027-01-16 22:00" --maintenance-window-duration "03:00" \
  --maintenance-window-time-zone "W. Europe Standard Time" --maintenance-window-recur-every "Month Third Saturday" \
  --reboot-setting IfRequired \
  --install-patches-linux-parameters "classifications-to-include=[Critical,Security]" \
  --install-patches-windows-parameters "classifications-to-include=[Critical,Security]"
```

## Install at once

```bash
az vm install-patches --resource-group <rg> --name <vm> --maximum-duration PT2H \
  --reboot-setting IfRequired --classifications-to-include-linux Critical Security
```

This can **restart the server**. Before that: is there a backup, does the application know, and is a second server running?

## Afterwards

1. **History** in Update Manager: which servers failed?
2. Does the application work? A successful update says nothing about that.
3. Which servers still need a restart?
4. Servers that were off during the time get nothing. Look for them.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Schedule runs, but nothing is installed | Wrong setting of the VM | Customer Managed Schedules |
| Schedule doesn't run after a move | VM is in another group or subscription | Assign the schedule again |
| "Maintenance window exceeded" | Too many updates or slow restart | Longer time, or more often |
| Error on Linux | Another program uses `apt` or `dnf`, or the server can't reach its sources | Run the package manager in the VM and read the message |
| Error on Windows | Windows Update itself | `Get-WindowsUpdateLog` |

## Sources

- [Settings](https://learn.microsoft.com/azure/update-manager/manage-update-settings)
- [Schedules](https://learn.microsoft.com/azure/update-manager/scheduled-patching)
- [Dynamic scopes](https://learn.microsoft.com/azure/update-manager/dynamic-scope-overview)
- [Known problems](https://learn.microsoft.com/azure/update-manager/troubleshoot)

## See also

- [Virtual Machines](../virtual-machines/index.md)
- [Boot Diagnostics](../boot-diagnostics/index.md)
