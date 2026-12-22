---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Find DNS problems step by step: which server answers, where the wrong answer comes from, Active Directory checks with dcdiag, and what each error means."
---
# DNS Troubleshooting

<div class="kb-summary">
Follow the query from the client to the server that owns the zone. The first place with a wrong answer is where the problem is.

*Applies to: Windows DNS Server, BIND 9 and any client*
</div>

## Before you begin

- **Access:** the client with the problem, and read access to the DNS servers
- **Collect:** the exact name, the error, the client's address, and when it started
- **Ask:** one name or all? One client or all? Inside, outside or both?

---

## Find the place

```d2
direction: down

i: "Does it work with\nthe IP address?" {shape: diamond}
n: "Not DNS. Check network,\nfirewall and the service"
s: "Is the answer right if you ask\nthe client's DNS server?" {shape: diamond}
l: "Client: cache, hosts file,\nwrong DNS server, search domain"
a: "Is it right on the server\nthat owns the zone?" {shape: diamond}
r: "Resolver: cache,\nforwarder, DNSSEC"
z: "Zone: record missing or wrong,\nor not copied yet"

i -> n: "No"
i -> s: "Yes"
s -> l: "Yes"
s -> a: "No"
a -> r: "Yes"
a -> z: "No"
```

```bash
# 1. Which DNS servers does the client use?
resolvectl status          # Linux. Windows: Get-DnsClientServerAddress

# 2. Ask the client's server
dig @<client-dns-server> <name>

# 3. Who owns the zone? Ask that server, without recursion
dig <zone> NS +short
dig +norecurse @<name-server> <name>

# 4. Is port 53 open, also with TCP?
dig +tcp @<server> <name>
```

**Check every DNS server of the client**, one by one. If only one is wrong, the problem comes and goes.

---

## What the error means

| Error | Meaning | Do this |
|---|---|---|
| `NXDOMAIN` | The name doesn't exist on the server that owns the zone | Add the record, or use the right internal server |
| `SERVFAIL` | The resolver got no valid answer | Test its forwarders. Try `dig +cd`: if that works, DNSSEC fails |
| `REFUSED` | Access rules of the server | Allow the client's network, or ask another server |
| Timeout | No reply | DNS service, firewall for UDP **and** TCP 53 |
| Old address | Cache or old record | Compare the TTL. If it goes down, wait or empty the cache |

If DNSSEC fails for somebody else's domain, tell its owner. **Don't switch validation off** for everything. An exception for that one domain, with an end date, is enough.

---

## Active Directory

Domain members must use **only internal DNS servers**. A public server as the "second" one causes sign-in problems that come and go, because Windows doesn't ask the next server when the first one says "doesn't exist".

```powershell
# DNS test of one domain controller, then a short summary for all
dcdiag /test:dns /s:<dc> /v
dcdiag /test:dns /e /f:C:\Temp\dcdiag-dns.txt

# Can clients find a domain controller?
Resolve-DnsName _ldap._tcp.dc._msdcs.<domain> -Type SRV
nltest /dsgetdc:<domain> /force

# Does Active Directory replicate?
repadmin /replsummary
```

If service records are missing, let the domain controller register them again:

```powershell
nltest /dsregdns
ipconfig /registerdns
```

**Does every domain controller know the record?**

```powershell
(Get-ADDomainController -Filter *).HostName | ForEach-Object {
  [pscustomobject]@{
    DC      = $_
    Address = (Resolve-DnsName <name> -Type A -Server $_ -DnsOnly -ErrorAction SilentlyContinue).IPAddress -join ', '
  }
}
```

---

## Windows DNS Server

```powershell
Get-Service DNS
Get-DnsServerZone | Select-Object ZoneName, ZoneType, IsPaused, IsShutdown, DynamicUpdate
Show-DnsServerCache | Select-Object -First 50          # the records in the cache
Get-WinEvent -LogName "DNS Server" -MaxEvents 50 | Select-Object TimeCreated, Id, Message
```

| Event | Meaning |
|---|---|
| 4013 | DNS waits for Active Directory to finish its first replication |
| 4016 | An Active Directory operation timed out. Look at the health of Active Directory |
| 4004 | The zone couldn't be read from Active Directory |
| 2501, 2502 | Scavenging ran, with or without removed records |

---

## Protect the server

- Allow **secure updates only** and zone transfers only to your own servers.
- Don't answer recursive queries from the internet.
- Leave the cache protection on. `Get-DnsServerCache` should show `EnablePollutionProtection : True`.
- A wrong record that nobody on your team made is a security incident. Save the logs first.

---

## Verify resolution

- [ ] The right answer comes from **every** DNS server that clients use
- [ ] The application works, not only `nslookup`
- [ ] Reverse lookup works, if it's needed
- [ ] Monitoring checks this name from now on

---

## Sources

- Microsoft: [DNS event 4013](https://learn.microsoft.com/troubleshoot/windows-server/networking/troubleshoot-dns-event-id-4013) and [events 4016 and 4004](https://learn.microsoft.com/troubleshoot/windows-server/networking/event-4016-4004-dns-updates-time-out)
- Microsoft: [dcdiag](https://learn.microsoft.com/windows-server/administration/windows-commands/dcdiag)

## See also

- [Known Issues](known-issues.md)
- [Lookups](../lookups/index.md)
- [Forwarders](../forwarders/index.md)
