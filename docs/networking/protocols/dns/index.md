---
title: DNS
tags:
  - networking
description: "DNS explained: how names become addresses, record and zone types, ports, everyday commands for Linux and Windows, and quick help for common problems."
---

# DNS

<div class="kb-summary">
DNS turns names into addresses. Almost everything depends on it: Active Directory, certificates, email, monitoring and storage. When "nothing works", check DNS early.

*Applies to: Windows DNS Server, BIND 9 and any DNS client*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="records/"><strong>Records</strong><span>Record types, adding and removing them, and cleaning up old ones.</span></a>
<a class="kb-card" href="zones/"><strong>Zones</strong><span>Zone types, transfers, delegation and replication.</span></a>
<a class="kb-card" href="lookups/"><strong>Lookups</strong><span>Test names with dig, nslookup and PowerShell, and read the answer.</span></a>
<a class="kb-card" href="forwarders/"><strong>Forwarders</strong><span>Where your server asks for names it doesn't know.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Find the cause step by step.</span></a>
</div>

## Two kinds of server

- An **authoritative** server holds the zone and gives the official answer.
- A **resolver** (recursive server) finds the answer for clients and keeps it in its cache for a while.

One server can do both, as domain controllers often do. A server that faces the internet should do **only one**. An open resolver on the internet is misused for attacks.

## Record types

| Type | Points to | Example |
|---|---|---|
| A | IPv4 address | `host.example.com → 192.0.2.10` |
| AAAA | IPv6 address | `host.example.com → 2001:db8::10` |
| CNAME | Another name | `www.example.com → host.example.com` |
| MX | Mail server, with a priority. The lowest number is tried first | `example.com → 10 mail.example.com` |
| PTR | Name for an address | `10.2.0.192.in-addr.arpa → host.example.com` |
| NS | Name servers of a zone | `example.com → ns1.example.com` |
| SOA | Basic settings of the zone, with its serial number | |
| SRV | Server and port of a service | `_ldap._tcp.example.com → 0 100 389 dc01.example.com` |
| TXT | Text, such as SPF, DKIM and DMARC for email | |
| CAA | Which certificate authorities may issue for the domain | `0 issue "ca.example.net"` |

## Ports

| Port | Use |
|---|---|
| 53 UDP | Normal queries |
| 53 TCP | Large answers and zone transfers. **Clients need it too**, so don't block it |
| 853 TCP | DNS over TLS |
| 443 TCP | DNS over HTTPS |

## Everyday commands

```bash
dig host.example.com                    # the normal way to look up a name
dig @192.0.2.53 host.example.com        # ask one server
dig -x 192.0.2.10                       # name for an address
dig +trace host.example.com             # follow the way from the root servers
resolvectl status                       # which servers does this Linux computer use?
resolvectl flush-caches                 # empty the systemd-resolved cache
```

```powershell
Resolve-DnsName host.example.com
Resolve-DnsName host.example.com -Server 192.0.2.53
Get-DnsClientServerAddress              # which servers does this computer use?
Clear-DnsClientCache                    # same as ipconfig /flushdns
```

## Quick help

| Answer | Meaning | First check |
|---|---|---|
| `NXDOMAIN` | The name doesn't exist, says this server | Spelling, and whether you asked the right server |
| `NOERROR` without an answer | The name exists, but not with this type | For example, there's an A record but no AAAA |
| `SERVFAIL` | The server couldn't find a valid answer | Its forwarders, or DNSSEC |
| `REFUSED` | The server isn't allowed to answer you | Its access rules |
| Timeout | No answer | Network, firewall, DNS service |
| Old address | Something still has it in its cache | The [TTL](lookups/index.md#ttl) |
