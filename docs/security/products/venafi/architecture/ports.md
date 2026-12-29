---
tags:
  - venafi
  - certificates
  - pki
  - networking
  - firewall
  - ports
  - security
description: "Firewall ports for Venafi: from users, to the database, to Microsoft and public CAs, to servers and load balancers, and for logs and email."
---
# Venafi — Ports and Network Requirements

<div class="kb-summary">
Which ports Venafi needs, and in which direction.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
u: "Users, API"
v: "Venafi servers"
d: "SQL Server"
c: "CA"
t: "Servers"
l: "Logs, email"
u -> v: "443"
v -> d: "1433"
v -> c: "443, or 135\nand high ports"
v -> t: "22, 443, 5986"
v -> l: "514, 25, 587"
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Venafi starts almost all connections.** The servers don't need a way back to it
- Only open what you use. Without a Microsoft CA, for example, you don't need port 135
- You can choose which Venafi server does which work. Then only this server needs the port

## To Venafi

| Port | From | What for |
|---|---|---|
| **443** TCP | Users, programs, Server Agents | Web pages and API |
| 80 TCP | Devices with SCEP, time stamps | **Only if you use these.** Otherwise keep it closed |
| 50443 TCP | Devices with EST | Only if you use EST |

## Between the Venafi Servers

| Port | What for |
|---|---|
| 8883 TCP | *Message Bus*, encrypted. Don't use 1883, because it isn't encrypted |

Port 689 is only used inside each server. **Don't open it.**

## From Venafi to the Basic Services

| Port | To | What for |
|---|---|---|
| **1433** TCP | SQL Server | Database. All Venafi servers need it |
| 636 TCP | Domain controllers | Sign-in and groups, encrypted |
| 53 TCP and UDP | DNS server | Names |
| 123 UDP | Time server | The right time |
| 25 or 587 TCP | Email server | Warnings |
| 514 UDP, or your TLS port | Log system | Events |
| 161 UDP | SNMP system | Only if you use it |
| 445 TCP | File server | Reports, only if you use it |
| Port of the HSM | HSM | All Venafi servers, if you use one |

For the traps that it sends, an SNMP system often listens on UDP 162. Check the port in your channel.

## From Venafi to a CA

| CA | Port |
|---|---|
| Microsoft CA | **135** TCP and **49152–65535** TCP |
| DigiCert, Sectigo, GlobalSign and others | 443 TCP |
| CRLs, to see if a certificate is revoked | Mostly 80 TCP |

You can make the high ports fewer on the CA. See [Microsoft's guide](https://learn.microsoft.com/troubleshoot/windows-server/networking/configure-rpc-dynamic-port-allocation-with-firewalls).

## From Venafi to Servers

| Port | To |
|---|---|
| 22 TCP | Linux and Unix, over SSH |
| 443 TCP | F5, NetScaler and other devices with an API |
| 5986 TCP | Windows, with WinRM and TLS |
| 135 and 49152–65535 TCP | IIS, the older way with DCOM |
| The port of the service, for example 443 | Checks and network scans |
| 21 TCP | IBM DataPower. **FTP isn't encrypted** |

## Verify

On a Venafi server:

```powershell
Test-NetConnection "<sql_server>" -Port 1433
Test-NetConnection "<ca_server>" -Port 135
Test-NetConnection "<windows_server>" -Port 5986
Test-NetConnection "<linux_server>" -Port 22
```

From a user's computer:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://<venafi_server>/aperture/
```

If curl doesn't trust the certificate, **don't turn the check off**. Give it your CA file with `--cacert`.

## See also

- [How it works](how-it-works/index.md)
- [Vendor: network needs](https://docs.venafi.com/Docs/current/TopNav/Content/Install/r-network-connectivity-requirements.php)
- [Active Directory — Ports](../../../../compute/windows-server/active-directory/architecture/ports.md)
