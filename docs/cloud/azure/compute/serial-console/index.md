---
tags:
  - azure
  - compute
description: "Azure Serial Console: prepare it before you need it, repair fstab, firewall and SSH on Linux, use SAC on Windows, and who should have access."
---
# Serial Console

<div class="kb-summary">
The Serial Console is like a keyboard and screen directly at the server. It works even if network, firewall or SSH in the VM are broken.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

you: "Your browser"
az: "Azure portal"
sp: "Serial port\nof the VM"
os: "Sign-in"

you -> az -> sp -> os
```

## Prepare it now

On the day of the problem it's too late for some of this.

- [Boot diagnostics](../boot-diagnostics/index.md) is turned on.
- There's a **local user with a password**. An SSH key isn't enough here. Keep the password in a vault, one for each server.
- Your role is at least "Virtual Machine Contributor".
- Your company's firewall allows `*.serialconsole.azure.com`.
- You've tried it once.

## Open it

In the portal: the VM → **Help** → **Serial console**. Then press **Enter**. Or:

```bash
az extension add --name serial-console
az serial-console connect --resource-group <rg> --name <vm>
```

The VM must be running. You see what the server writes, and others can see what you do if they open the console too.

## Linux: wrong line in /etc/fstab

The server stops with `emergency mode`. Give the root password, or sign in, and then:

```bash
mount -o remount,rw /
cp /etc/fstab /etc/fstab.bak
vi /etc/fstab          # put # in front of the wrong line, or add nofail
findmnt --verify
reboot
```

If root has no password, use a [repair VM](../boot-diagnostics/index.md#repair-the-disk).

## Linux: SSH or firewall

```bash
systemctl status sshd ssh --no-pager
sshd -t                         # shows mistakes in the settings
journalctl -u ssh -u sshd -n 50 --no-pager
ss -tlnp | grep ':22'
ip -br address; ip route
firewall-cmd --list-all         # Red Hat
ufw status verbose              # Ubuntu
```

Correct the rule that's wrong. Don't turn off the whole firewall.

## Windows: SAC

You see `SAC>`. That's a small program for emergencies.

| Command | Meaning |
|---|---|
| `cmd` | Opens a command window as a new channel |
| `ch -si 1` | Changes to channel 1. Then sign in |
| `i` | Shows IP addresses |
| `t` | Lists programs |
| `restart` | Restarts |

In the command window, `powershell` starts PowerShell:

```powershell
Get-Service TermService, WinRM
Get-NetFirewallRule -DisplayGroup "Remote Desktop" | Format-Table DisplayName, Enabled, Profile
Enable-NetFirewallRule -DisplayGroup "Remote Desktop"
Get-NetIPAddress -AddressFamily IPv4
ipconfig /renew
```

The IP address in the VM should come from DHCP. If somebody set a fixed one by hand that's different from the one in Azure, the VM isn't reachable. Set fixed addresses only in Azure, at the network card.

**No `SAC>`?** Turn it on while the server still works, then restart:

```powershell
bcdedit /ems '{current}' on
bcdedit /emssettings EMSPORT:1 EMSBAUDRATE:115200
```

## Password forgotten

```bash
az vm user reset-ssh --resource-group <rg> --name <vm>     # Linux: SSH settings back to default
```

For a new password, use **Help** → **Reset password** in the portal. This needs a working VM agent. It doesn't work on domain controllers.

## Who may use it?

Whoever has the role can restart the server, but still needs a user and password of the server. To turn it off for a whole subscription, see the guide under Sources. Think twice: you'll miss it in an emergency.

## Common problems

| Problem | Solution |
|---|---|
| "Web socket is closed" | Allow `*.serialconsole.azure.com` in your firewall |
| "requires a virtual machine to be running" | Start the VM |
| Nothing appears | Press **Enter**. On Linux check `console=ttyS0` and `systemctl status serial-getty@ttyS0` |
| "not enabled for this subscription" | Ask the administrator of the subscription |

## Sources

- [Linux](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/linux/serial-console-linux)
- [Windows](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/windows/serial-console-windows)
- [Errors](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/windows/serial-console-errors)
- [Turn on and off, rights](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/windows/serial-console-enable-disable)

## See also

- [Boot Diagnostics](../boot-diagnostics/index.md)
- [Virtual Machines](../virtual-machines/index.md)
