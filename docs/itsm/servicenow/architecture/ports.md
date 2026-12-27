---
tags:
  - servicenow
  - itsm
  - networking
  - firewall
  - ports
description: "ServiceNow ports: HTTPS to the instance, download site and certificate check for the MID Server, SSH, WMI, WinRM and SNMP to targets, with tests."
---
# ServiceNow — Ports and Network Requirements

<div class="kb-summary">
Users and systems need HTTPS to the instance. The MID Server also needs access to the systems it works with. Nothing has to be opened from the internet to the inside.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

u: "Users"
m: "MID Server"
i: "Instance"
d: "install.\nservice-now.com"
o: "Certificate check\nocsp.digicert.com"
l: "Linux"
w: "Windows"
n: "Network devices"

u -> i: "443"
m -> i: "443"
m -> d: "443"
m -> o: "80"
m -> l: "22"
m -> w: "135 and\ndynamic ports"
m -> n: "161 UDP"
```

## Before you begin

- You need the IP address of each MID Server and a list of the networks it should work in.
- Ask for the firewall rules early. They often take longer than the installation.

## To the outside

| From | To | Port | For |
|---|---|---|---|
| Users | `<instance>.service-now.com` | 443 TCP | Website, app |
| Your systems | `<instance>.service-now.com` | 443 TCP | REST interface |
| MID Server | `<instance>.service-now.com` | 443 TCP | Get work, return results |
| MID Server | `install.service-now.com` | 443 TCP | **Automatic updates.** If it's blocked, the MID Server stops after an upgrade of the instance |
| MID Server | `ocsp.digicert.com`, or that of another certificate authority | 80 TCP | Check whether a certificate was revoked. It's HTTP on purpose |

A proxy that opens HTTPS connections must use a certificate that the MID Server trusts.

## From the MID Server to your systems

Only open what you use:

| Target | Port | For |
|---|---|---|
| Linux, Unix | 22 TCP | SSH |
| Windows | 135 TCP, plus dynamic ports, usually 49152–65535 | WMI |
| Windows | 5985 or 5986 TCP | PowerShell remoting (WinRM) |
| Network devices, printers | 161 UDP | SNMP |
| Storage and others with CIM | 5989 or 5988 TCP | WBEM. Prefer 5989, it's encrypted |
| vCenter, cloud, other APIs | 443 TCP | REST |
| Domain controllers | 636 TCP | LDAPS |
| Databases | The database's port, such as 1433, 1521, 5432 | Only for imports with JDBC |

## Into your network

Nothing from the internet. Only if devices **send** something to the MID Server, such as SNMP traps (162 UDP), it has to be allowed inside your network.

An **LDAP connection without a MID Server** would need access from the internet to your domain controller. Don't do that. Use single sign-on for signing in, and a MID Server for importing users.

## Verify

From the MID Server on Linux:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://<instance>.service-now.com/      # 200 or 302
curl -sS -o /dev/null -w '%{http_code}\n' https://install.service-now.com/         # any number = reachable
nc -zv -w 5 linux01.example.com 22
nc -zv -w 5 win01.example.com 135
```

On Windows:

```powershell
Test-NetConnection <instance>.service-now.com -Port 443
Test-NetConnection win01.example.com -Port 135
```

| Result | Meaning |
|---|---|
| *Connection refused* | Target reached, but nothing is listening there |
| *Timed out* | A firewall drops it, or the route is missing |
| Certificate error | Usually a proxy that opens the connection. **Don't switch off the check** |

`nc` can't really test SNMP because UDP doesn't answer. Use `snmpwalk` with version 3, or *Quick Discovery* in ServiceNow.

## Sources

- [Connection prerequisites](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/c_MIDServerConnectionPrerequisites.html)
- [System requirements and certificate check](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/r_MIDServerSystemRequirements.html)

## See also

- [ServiceNow — Integration Patterns](integrations/index.md)
- [ServiceNow — Initial Instance Setup](../deploy/index.md)
