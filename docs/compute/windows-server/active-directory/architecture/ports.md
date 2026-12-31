---
tags:
  - active-directory
  - windows-server
  - networking
  - firewall
  - ports
  - identity
description: "Firewall ports for Active Directory: clients, apps, domain controllers and admin tools, and how to use fixed RPC ports."
---
# Active Directory — Ports and Network Requirements

<div class="kb-summary">
The firewall ports that clients, apps, admin tools and other domain controllers (DCs) need to reach a DC.

*Applies to: Windows Server 2019 / 2022 / 2025 Active Directory*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
cl: "Clients and\nmember servers"
ap: "Other apps\nand Linux"
dc: "Domain controller"
dc2: "Other domain\ncontrollers"
cl -> dc: "sign-in, policy,\nRPC"
ap -> dc: "LDAPS,\nKerberos"
dc -> dc2: "replication:\n135 and RPC"
```

## Before you begin

- You need the DC addresses, the client networks and a change window for the firewall.
- Not every port is needed everywhere. Microsoft says so too. Open what your setup uses, and test it.
- RPC uses port 135 first, then a **dynamic port from 49152 to 65535**. If only 135 is open, sign-in and replication fail in confusing ways.

## Clients and member servers to a DC

| Port | Protocol | Used for |
|---|---|---|
| 53 | TCP, UDP | DNS, if the DC is the DNS server |
| 88 | TCP, UDP | Kerberos sign-in |
| 123 | **UDP** | Time |
| 135 | TCP | RPC endpoint mapper: tells the client which dynamic port to use |
| 389 | TCP, **UDP** | LDAP. **UDP is needed to find a DC** |
| 445 | TCP | SMB: Group Policy files (SYSVOL) and logon scripts |
| 464 | TCP, UDP | Password change |
| 49152–65535 | TCP | RPC for Netlogon and account lookups, unless you set [fixed ports](#fixed-rpc-ports) |

The Microsoft LDAP client can also ping the DC while it waits for an answer. If ping is blocked, slow requests can time out.

## Other apps and Linux to a DC

| Port | Protocol | Used for |
|---|---|---|
| 636 | TCP | LDAPS |
| 389 | TCP | LDAP. Use it with StartTLS, or with signing |
| 3269 | TCP | Global catalog over TLS, for a forest with several domains |
| 3268 | TCP | Global catalog without TLS |
| 88 | TCP, UDP | Kerberos |

- LDAPS works when the DC has a suitable certificate. You don't turn it on with Group Policy.
- **Windows Server 2025 requires LDAP signing by default in new deployments**, and after an upgrade if no signing policy was set. Apps that send a plain password over 389 stop working. Find them before you upgrade: events **2887** and **2889** in the Directory Service log.

## DC to DC

| Port | Protocol | Used for |
|---|---|---|
| 135 | TCP | RPC endpoint mapper |
| 49152–65535 | TCP | Directory replication and SYSVOL replication (DFSR). **Both use RPC** |
| 53 | TCP, UDP | DNS |
| 88 | TCP, UDP | Kerberos |
| 123 | UDP | Time |
| 389 | TCP, UDP | LDAP |
| 445 | TCP | SMB. DFSR itself uses it only when it creates a new, empty replicated folder |
| 464 | TCP, UDP | Password change |
| 636, 3268, 3269 | TCP | LDAPS and global catalog, if you use them |

The list is the same inside a site and between sites.

## Admin tools to a DC

| Port | Protocol | Used for |
|---|---|---|
| 9389 | TCP | Active Directory Web Services. **The Active Directory PowerShell module needs it** |
| 135 and 49152–65535 | TCP | Older consoles and remote WMI |
| 389 | TCP | Directory consoles |
| 445 | TCP | Files on the DC |
| 5985 / 5986 | TCP | PowerShell remoting |
| 3389 | TCP, UDP | Remote Desktop |

Allow these only from admin workstations or jump hosts.

## Fixed RPC ports

You can give RPC fixed ports, so the firewall doesn't need the whole range. Set **both** values on **every** DC, with a **different** free port for each:

| Registry key under `HKLM\SYSTEM\CurrentControlSet\Services` | Value (DWORD) | To apply it |
|---|---|---|
| `NTDS\Parameters` | `TCP/IP Port` | Restart the DC |
| `Netlogon\Parameters` | `DCTcpipPort` | Restart the Netlogon service |

- **Clients use both ports too**, not only other DCs. Open both ports from the client networks.
- If both values use the same port, event **5809** reports a conflict. The same event can appear after a Netlogon restart with a unique port, and Microsoft says you can ignore it then.
- DFSR isn't covered by these values. It needs its own fixed port, or the dynamic range.
- Back up the registry first, change one DC at a time, and check replication before the next one. Keep the dynamic range open until every DC works.

## Verify

Run this on a client. It only tests the connection:

```powershell
$dc = 'dc01.example.com'
53, 88, 135, 389, 445, 464, 636, 9389 | ForEach-Object {
  $r = Test-NetConnection -ComputerName $dc -Port $_ -WarningAction SilentlyContinue
  '{0,5}  {1}' -f $_, $r.TcpTestSucceeded
}
nltest /dsgetdc:example.com
Resolve-DnsName -Type SRV _ldap._tcp.dc._msdcs.example.com
```

- `Test-NetConnection` tests **TCP only**. `nltest` finding a DC is the better test for UDP 389.
- `False` for 636 can also mean the DC has no certificate.

On a DC, check replication:

```powershell
repadmin /replsummary
repadmin /showrepl
```

It works when `fails` is 0 for every DC and the last success is recent.

Nothing here was run on a real domain.

Sources: [firewall for domains and trusts](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/config-firewall-for-ad-domains-and-trusts),
[port list for Windows services](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/service-overview-and-network-port-requirements),
[fixed RPC ports](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/restrict-ad-rpc-traffic-to-specific-port),
[LDAP signing](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-signing)

---

## See also

- [Active Directory — How It Works](how-it-works.md)
- [Active Directory — Authentication](../security/authentication.md)
- [Active Directory — Diagnostics](../troubleshooting/diagnostics.md)
- [Windows Server — Ports](../../architecture/ports.md)
