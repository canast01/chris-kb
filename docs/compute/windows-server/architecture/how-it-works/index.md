---
tags:
  - architecture
  - windows
description: "How Windows Server works: roles and features, services, Server Core or Desktop, and the differences between the editions."
---
# Windows Server — How It Works

<div class="kb-summary">
How Windows Server works: roles and features, services, Server Core or Desktop, and the differences between the editions.

*Applies to: Windows Server 2019 / 2022 / 2025*
</div>

A new Windows Server does very little. You add a **role**, and that installs services. You rarely need to sign in on it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Your PC: PowerShell, RSAT\nor Admin Center"
w: "Windows Server"
r: "Roles: the main jobs,\nsuch as DNS or web server"
f: "Features: extras, such\nas failover clustering"
s: "Services run in\nthe background"
a -> w: "remote"
w -> r
w -> f
r -> s
f -> s
```

**One server, one main role.** Then an update or a fault only affects one thing. This is most important for domain controllers.

## Look at a Server

These commands only read:

```powershell
# which roles and features are installed
Get-WindowsFeature | Where-Object Installed

# services that should run, but don't
Get-CimInstance Win32_Service -Filter "StartMode='Auto' AND State<>'Running'"

# the last errors
Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2} -MaxEvents 20
```

Some services in the second list start only when needed, or stop when they're done. So not every one is a fault.

| Part | What it does | Where you see it |
|---|---|---|
| Services | Programs without a window | `Get-Service` |
| Event log | What happened, and when | `Get-WinEvent` |
| Registry | Settings of Windows and programs | `regedit`. **Export a key before you change it** |
| Group Policy | Settings from Active Directory | `gpresult /r` |
| WinRM | Lets you use PowerShell from your PC | Ports 5985 and 5986 |
| Task Scheduler | Starts things at set times | `Get-ScheduledTask` |

**A setting keeps coming back?** Then Group Policy sets it. Change it there, not on the server.

## Server Core or Desktop?

| | Server Core | Desktop Experience |
|---|---|---|
| Windows and menus | No | Yes |
| Updates and attack points | Fewer | More |
| Managed with | PowerShell, `sconfig`, or from your PC | Also on the server itself |
| Choose it for | Most roles: AD, DNS, DHCP, files, Hyper-V | Programs that need a desktop |

Microsoft recommends Server Core if nothing needs the desktop. **You can't change it later.** You'd have to install the server again ([Microsoft](https://learn.microsoft.com/en-us/windows-server/get-started/install-options-server-core-desktop-experience)).

## Standard or Datacenter?

| | Standard | Datacenter |
|---|---|---|
| Windows VMs you may run, when all cores have a licence | 2 | As many as you like |
| Storage Spaces Direct | No | Yes |
| Roles such as AD, DNS, files, web, Hyper-V | Yes | Yes |

- **Many Windows VMs on one host?** Then Datacenter soon costs less.
- Standard can be changed to Datacenter later, without a new installation. **The other way isn't possible.**
- Most servers also need **CALs**, licences for the users or devices.

Source: [the editions](https://learn.microsoft.com/en-us/windows-server/get-started/editions-comparison).

## See also

- [Design Standards](../design-standards/index.md)
- [Deploy](../../deploy/index.md)
- [Procedures](../../operations/procedures/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
