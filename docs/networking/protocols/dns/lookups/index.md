---
tags:
  - networking
description: "Test DNS with dig, nslookup and Resolve-DnsName: read the answer, understand the TTL and caches, and find out why two tools show different results."
---
# DNS Lookups

<div class="kb-summary">
Test a name the right way: ask the server that the client uses, then the server that owns the zone, and compare.

*Applies to: Linux, macOS and Windows*
</div>

```d2
direction: right

c: "Application"
l: "Hosts file and\ncache on the computer"
r: "Resolver\nwith its own cache"
a: "Authoritative server\nof the zone"

c -> l -> r -> a
a -> r: "answer with TTL"
r -> c: "the rest of the TTL"
```

---

## dig

```bash
dig www.example.com                      # normal lookup
dig +short www.example.com               # only the answer
dig @192.0.2.53 www.example.com          # ask one server
dig www.example.com AAAA                 # another type
dig -x 192.0.2.10                        # name for an address
dig example.com NS +short                # who owns the zone?
dig +norecurse @192.0.2.53 www.example.com   # only what this server already knows
dig +trace www.example.com               # start at the root servers
```

**Read the answer:**

| Part | Tells you |
|---|---|
| `status: NOERROR` or `NXDOMAIN` | The name exists, or it doesn't |
| `flags: aa` | The answer comes from the server that owns the zone |
| `flags: ra` | This server looks up names for others |
| `flags: ad` | DNSSEC was checked and is valid |
| Number in the answer line | The TTL in seconds. If it goes down each time, the answer comes from a cache |
| `SERVER:` | **Who answered.** Always look at it |

`dig +trace` skips your own resolver. Use it for public names, not for internal ones.

---

## Windows

```powershell
Resolve-DnsName www.example.com                       # like an application, with cache and hosts file
Resolve-DnsName www.example.com -Server 192.0.2.53 -DnsOnly   # ask one server
Resolve-DnsName _ldap._tcp.dc._msdcs.corp.example.com -Type SRV   # domain controllers
Resolve-DnsName 192.0.2.10                            # name for an address
Get-DnsClientCache | Where-Object Entry -like "*example*"
```

```cmd
nslookup www.example.com. 192.0.2.53
nslookup -type=MX example.com
```

`nslookup` asks the DNS server directly and ignores the cache and hosts file. It may also add your domain to the name. **A dot at the end prevents that.** So if `nslookup` works but the application doesn't, look at the cache and the hosts file.

On Linux, `getent hosts www.example.com` shows what applications get. `dig` ignores the hosts file as well.

---

## TTL

The time to live says how many seconds others may keep the answer.

| You see | Reason |
|---|---|
| The old address after a change | A cache keeps it until the TTL ends |
| "Doesn't exist" for a record you just added | The **missing** answer was cached too. How long depends on the zone's SOA record |
| Different answers from two servers | One has an old copy, or they have different zones |

```bash
# Empty the cache: Linux, then macOS
resolvectl flush-caches
sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder
```

```powershell
Clear-DnsClientCache          # on the computer
Clear-DnsServerCache          # on a Windows DNS server
```

Browsers and Java programs often have their own cache. You can't empty the caches of other companies, so [lower the TTL before a change](../records/index.md#change-an-address-without-an-outage).

---

## Sources

- [dig manual](https://bind9.readthedocs.io/en/stable/manpages.html#dig-dns-lookup-utility)
- Microsoft: [Resolve-DnsName](https://learn.microsoft.com/powershell/module/dnsclient/resolve-dnsname)
- [RFC 2308: negative caching](https://www.rfc-editor.org/rfc/rfc2308)

## See also

- [Troubleshooting](../troubleshooting/index.md)
- [Records](../records/index.md)
