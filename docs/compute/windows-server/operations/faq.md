---
tags:
  - windows
  - faq
  - operations
description: "Short answers about Windows Server: editions, versions, Server Core, updates, restarts, Remote Desktop, passwords and backups."
---
# Windows Server — Frequently Asked Questions

<div class="kb-summary">
Short answers about versions, updates, restarts, Remote Desktop and backups.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: right
a: "Supported version"
b: "Monthly updates"
c: "Tested backups"
a -> b -> c
```

## General

**Q: Which version should I install?**
A: Windows Server 2025, if your applications support it. It gets security updates until 14 November 2034. See the [support end dates](common-issues/index.md#support-end-dates).

**Q: Standard or Datacenter?**
A: Both have the same main features. Datacenter is for hosts with many Windows virtual machines, and adds features such as Storage Spaces Direct. Ask your license partner which one costs less for you.

**Q: Should I use Server Core?**
A: Yes, if the application supports it. It has no desktop, so there is less to attack and update. You manage it from another computer. You can't switch between Server Core and the desktop version later without installing again.

**Q: How do I see the version?**
A: Run `Get-ComputerInfo -Property WindowsProductName, OsBuildNumber`.

## Configuration

**Q: Can I use Remote Desktop for daily work?**
A: You can, but keep it for tasks that need it. Windows Admin Center, Server Manager and PowerShell remoting work without logging in to the server. Never open Remote Desktop to the internet.

**Q: What should I do with the local Administrator password?**
A: Let [Windows LAPS](../security/access-control/index.md#local-administrator-passwords) give every server a different one, and change it by itself.

**Q: Can I turn off Windows Firewall?**
A: No. Leave it on, and [open only the ports you need](procedures/index.md#open-a-firewall-port).

## Operations

**Q: How often should I install updates?**
A: Microsoft releases security updates every month. Install them on test servers first, then on the rest as soon as your team allows. See [Install monthly updates](install-upgrade/index.md#install-monthly-updates).

**Q: Does every update need a restart?**
A: Most monthly updates do. Windows Server 2025 can skip some of them with [hotpatch](install-upgrade/index.md#install-monthly-updates).

**Q: Is a VM snapshot a backup?**
A: No. It usually sits on the same storage as the VM, so both can be lost together. Use a [real backup](backup-restore/index.md).

**Q: Can I go back after an upgrade?**
A: Plan to restore your backup. Test that restore before you start.

## Troubleshooting

**Q: Why did the server restart last night?**
A: Look for event 1074 in the System log. It names the program or person that asked for it. See [The server restarted by itself](../troubleshooting/common-issues/index.md#the-server-restarted-by-itself).

**Q: Why can't I log in with Remote Desktop?**
A: Check the network, the listener, the firewall and your permissions, in that order. See [Remote Desktop doesn't connect](../troubleshooting/common-issues/index.md#remote-desktop-doesnt-connect).

**Q: Can I delete files in `C:\Windows\WinSxS` to free space?**
A: No, that can break Windows. See [A drive is full](../troubleshooting/common-issues/index.md#a-drive-is-full).

## See also

- [Windows Server — Procedures](procedures/index.md)
- [Windows Server — Health checks](health-checks/index.md)
