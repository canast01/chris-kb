---
tags:
  - networking
  - troubleshooting
description: "A name isn't found, or gives the wrong address? Find out if it is the computer, the DNS server, the record or the forwarder, on Windows and Linux."
---
# DNS Resolution Failures

<div class="kb-summary">
A name isn't found, or gives the wrong address? Find out who is wrong.

*Applies to: Windows Server DNS, BIND, and Linux and Windows clients*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Ask from\nyour computer"
s: "Ask the DNS\nserver directly"
l: "Your computer:\ncache, settings"
z: "The server: record,\nzone, forwarder"
c -> s: "wrong"
s -> l: "right here"
s -> z: "wrong too"
```
## Before you begin

- **Write down:** the exact error, the time, from **where** to **where**, and which port
- **Ask:** since when, and what was changed just before?
- **Safe steps:** everything here only reads, unless it says something else

## 1. Ask Twice

Once the normal way, and once **directly to your DNS server**:

```bash
# Linux
getent hosts <name>
dig <name> @<dns-server>
```

```powershell
# Windows
Resolve-DnsName <name>
Resolve-DnsName <name> -Server <dns-server> -DnsOnly
```

- **Only the first is wrong:** it's [your computer](#your-computer)
- **Both are wrong:** it's [the server](#the-server)

Use the **full name**, such as `app01.corp.example.com`. `dig` doesn't add the end of the name by itself.

## 2. What Does It Say?

| Answer | Meaning | Look at |
|---|---|---|
| `NXDOMAIN` | this name doesn't exist | typing, the record, the wrong DNS server |
| `NOERROR`, but empty | the name exists, but not this type | you asked for A, and there's only AAAA or CNAME |
| `SERVFAIL` | the server couldn't find out | its forwarder, DNSSEC, a zone that didn't load |
| `REFUSED` | the server doesn't want to answer you | who may ask |
| No answer | you don't reach it | network, firewall. Port 53, **UDP and TCP** |
| Wrong address | an old record, or an old copy | both DNS servers, and the caches |

## Your Computer

```bash
# Linux: which DNS server does it use? Is there a fixed entry?
resolvectl status
cat /etc/resolv.conf
grep -i '<name>' /etc/hosts
```

```powershell
# Windows
Get-DnsClientServerAddress -AddressFamily IPv4
Select-String -Path C:\Windows\System32\drivers\etc\hosts -Pattern '<name>'
```

- Computers in a domain use **only** company DNS servers. A public one as second server causes errors that come and go
- **Empty the cache** of your computer. This is harmless: `Clear-DnsClientCache` or `sudo resolvectl flush-caches`

## The Server

### Windows

```powershell
# Only reading
Invoke-Command -ComputerName <dc> { Get-Service DNS }
Get-DnsServerResourceRecord -ComputerName <dc> -ZoneName corp.example.com -Name app01
Get-DnsServerForwarder -ComputerName <dc>
Get-DnsServerZone -ComputerName <dc> | Select-Object ZoneName, ZoneType, IsDsIntegrated, IsPaused
```

### Linux with BIND

```bash
# Only reading
systemctl status named
sudo named-checkconf -z
sudo journalctl -u named --since "1 hour ago"
```

### Are all servers the same?

```bash
dig +short SOA corp.example.com @<dns-server-1>
dig +short SOA corp.example.com @<dns-server-2>
dig +short <name> @<dns-server-1>
dig +short <name> @<dns-server-2>
```

- **BIND:** the serial number must be the same on both
- **Windows:** serial numbers **may differ**, because each domain controller counts for itself. Compare the **records**. If they differ, check the replication: `repadmin /replsummary`

### Other companies and the internet

```bash
# Does the forwarder answer? This tells it the name, so ask only what it may know
dig <name> @<forwarder>
# Is DNSSEC the reason? If this works and the normal question doesn't: yes
dig <name> @<dns-server> +cd
```

`dig +trace` goes around your forwarders and asks the internet itself. So it **can't** show if a forwarder works.

## Active Directory

Computers find their domain controllers with these records:

```powershell
# All domain controllers, and the one with the PDC role
Resolve-DnsName _ldap._tcp.dc._msdcs.corp.example.com -Type SRV
Resolve-DnsName _ldap._tcp.pdc._msdcs.corp.example.com -Type SRV
```

Some are missing? On that domain controller, `nltest /dsregdns` writes them again. This is a change, but a safe one.

## Reverse Records (PTR)

They turn an address back into a name.

```bash
dig -x <address> +short
```

| Who needs them | Without them |
|---|---|
| Mail servers | others refuse your mail |
| NFS with names in its rules | access denied |
| Linux with Kerberos | a **wrong** record can break the sign-in. `rdns = false` in `krb5.conf` turns the question off |
| Windows with Kerberos | works without |

!!! warning "Corrected"
    An older version of this page said that `C_PRINCIPAL_UNKNOWN` comes from a missing PTR record. **It means that the user name isn't known.** See [Kerberos error codes](../../../security/troubleshooting/authentication-failures/index.md#kerberos-error-codes).

## Repair

**These steps change something.** Get approval first.

- **Record missing or old:** change it on one server, and wait until the others have it. Write down the old value
- **Record gone again and again:** look at scavenging, which deletes old records: `Get-DnsServerScavenging`
- **New Windows server isn't found:** run `ipconfig /registerdns` on it
- **Old answer stays:** it goes when its time (TTL) is over. Emptying the whole server cache also works, but then the server has to ask everything again

??? info "Two answers on purpose"

    Many companies give one address inside, and another one outside. That's normal (*split DNS*). Write down which one is right where.

    If a name is missing inside, but works outside: the inside zone needs its own record. It hides the one outside.
??? info "Look at every question for a short time"

    Only if nothing else helps. It writes a lot, and shows who looks for what.

    - **Windows:** DNS Manager → server → Properties → *Debug Logging*. Filter by one address, and set a size limit
    - **BIND:** `sudo rndc querylog on`, and afterwards `sudo rndc querylog off`

    Don't switch on everything at once. The old page did, and that can slow down a busy server.

## When to Call Someone

- **Security team, at once:** records changed and nobody knows why, or names lead to unknown addresses
- **Active Directory team:** domain controllers give different answers
- **Firewall team:** port 53 works with UDP, but not with TCP

## Verify resolution

- Ask **each** DNS server. All give the same answer
- The user tries the application again, not only the name
- Logging is off again

## See also

- [Network Connectivity](../network-connectivity/index.md)
- [DNS Records](../../protocols/dns/records/index.md)
- [Networking — Known Issues](../known-issues.md)
