---
tags:
  - windows-server
  - compute
  - networking
  - firewall
  - ports
description: "Firewall ports for Windows Server: remote management, event forwarding, updates, monitoring and backup."
---
# Windows Server — Ports and Network Requirements

<div class="kb-summary">
The firewall ports to manage, update, monitor and back up a Windows server.

*Applies to: Windows Server 2019 / 2022 / 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
ad: "Admin workstation\nor jump host"
s: "Windows server"
dc: "Domain controllers"
up: "WSUS or\nWindows Update"
ev: "Event collector"
ad -> s: "5985 / 5986,\n3389"
s -> dc: "sign-in, DNS,\ntime"
s -> up: "8530 / 8531\nor 80 / 443"
s -> ev: "5985 / 5986"
```

## Before you begin

- Allow management ports **only from admin workstations or jump hosts**. Never open Remote Desktop to the internet.
- Open only what you use. The server's own firewall and the network firewall must both allow it.

## Remote management to the server

| Port | Protocol | Used for |
|---|---|---|
| 5985 | TCP | PowerShell remoting and WinRM over HTTP |
| 5986 | TCP | WinRM over HTTPS. Needs a certificate and a listener |
| 3389 | TCP, UDP | Remote Desktop |
| 22 | TCP | OpenSSH, if you use it. Windows Server 2025 has it installed, but you still turn it on |
| 445 | TCP | File shares, including admin shares |
| 135 and 49152–65535 | TCP | Older consoles, remote WMI and other RPC tools |

**Is 5985 safe?** After sign-in, PowerShell remoting encrypts its traffic on **both** ports. In a domain, connect by **computer name**, so Kerberos also proves which server you reached. Use 5986 when Kerberos can't be used, such as with an IP address or a server outside the domain. Don't allow Basic authentication over 5985, because it has no encryption.

## Domain, DNS and time

A domain member needs several ports to its domain controllers. Use the
[Active Directory port list](../active-directory/architecture/ports.md#clients-and-member-servers-to-a-dc).

## Updates

| From the server to | Port | Notes |
|---|---|---|
| WSUS server | 8530 / 8531 TCP | HTTP and HTTPS. Older setups can use 80 and 443. **With HTTPS, keep the HTTP port open too** |
| Windows Update | 80 and 443 TCP | Allow Microsoft's **names**, not IP addresses, because the addresses change |

## Event forwarding

| From | To | Port |
|---|---|---|
| Server | Windows event collector | 5985 TCP (HTTP) or 5986 TCP (HTTPS), when the server starts the connection |
| Collector | Server | The same ports, when the collector starts the connection |

Windows event forwarding uses WinRM, **not syslog**. Port 514 is only for a separate syslog agent, so use that product's port list.

## Monitoring and backup

| Product | Port | Direction |
|---|---|---|
| Prometheus `windows_exporter` | 9182 TCP by default | Prometheus to the server. Its metrics page has no sign-in by default, so limit who can reach it |
| Backup agents | Different for each product | [Commvault](../../../backup/products/commvault/architecture/ports.md), [NetBackup](../../../backup/products/netbackup/architecture/ports.md), [Veeam](../../../backup/products/veeam/architecture/ports.md) |

For any other agent, use the vendor's port list.

## Failover clusters

Cluster nodes need more ports between them. See
[cluster ports](../sql-server/architecture/ports.md#failover-cluster-nodes).

## Verify

From the admin workstation:

```powershell
$s = 'server01.example.com'
5985, 3389, 445 | ForEach-Object {
  $r = Test-NetConnection -ComputerName $s -Port $_ -WarningAction SilentlyContinue
  '{0,5}  {1}' -f $_, $r.TcpTestSucceeded
}
Test-WSMan -ComputerName $s -Authentication Default
```

It works when the ports you need show `True` and `Test-WSMan` returns a version.

On the server:

```powershell
w32tm /query /status
nltest /dsgetdc:example.com
Get-NetTCPConnection -State Listen | Sort-Object LocalPort | Select-Object LocalAddress, LocalPort, OwningProcess
```

To make the server look for updates now, use this. `wuauclt /detectnow` was **removed in Windows Server 2016**:

```powershell
$AutoUpdates = New-Object -ComObject "Microsoft.Update.AutoUpdate"
$AutoUpdates.DetectNow()
```

Nothing here was run on a real server.

Sources: [port list for Windows services](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/service-overview-and-network-port-requirements),
[Remote Desktop ports](https://learn.microsoft.com/en-us/troubleshoot/windows-server/remote/ports-used-by-rds),
[PowerShell remoting security](https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/winrm-security),
[event forwarding](https://learn.microsoft.com/en-us/windows/win32/wec/setting-up-a-source-initiated-subscription),
[WSUS setup](https://learn.microsoft.com/en-us/windows-server/administration/windows-server-update-services/deploy/2-configure-wsus),
[WSUS ports](https://learn.microsoft.com/en-us/intune/configmgr/core/plan-design/hierarchy/ports),
[removed features](https://learn.microsoft.com/en-us/windows-server/get-started/removed-deprecated-features-windows-server),
[OpenSSH](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse),
[windows_exporter](https://github.com/prometheus-community/windows_exporter)

---

## See also

- [Active Directory — Ports](../active-directory/architecture/ports.md)
- [SQL Server — Ports](../sql-server/architecture/ports.md)
- [Ansible — Ports](../../../automation/ansible/architecture/ports.md)
