---
tags:
  - troubleshooting
  - dns
  - networking
  - known-issues
description: "Common DNS problems with cause and solution: names that don't resolve, Active Directory records, zone copies, split DNS, and changes that don't arrive."
---
# DNS — Known Issues

<div class="kb-summary">
Common DNS problems, each with its cause and solution. To find an unknown cause, start with [DNS Troubleshooting](index.md).

*Applies to: Windows DNS Server, BIND 9 and any client*
</div>

```d2
direction: right

c: "Client\ncache, hosts file,\nwrong server"
r: "Resolver\ncache, forwarder,\nDNSSEC"
z: "Zone\nrecord, copy,\ndelegation"

c -> r: "1. check here first"
r -> z: "2. then here"
```

## Before you begin

- Look at **which server** gave the wrong answer: `dig <name>` shows it in the line `SERVER:`.
- Write down the old record before you change it.

---

## Names that don't resolve

| Problem | Cause | Solution |
|---|---|---|
| It works sometimes | One of several DNS servers has other data or is down | Ask each server directly |
| `NXDOMAIN` for a name you just added | The missing answer is still in a cache | Wait, or empty the cache of client and resolver |
| Short name fails, full name works | The search domain is missing on the client | Set it with DHCP or Group Policy |
| Only long answers fail | TCP 53 or large UDP packets are blocked | Allow TCP 53 too |
| Outside names give `SERVFAIL` | The forwarder doesn't answer, or DNSSEC fails | [Test the forwarders](../forwarders/index.md#loops-and-slow-answers) |
| A `.local` name is slow or fails on Linux or macOS | `.local` belongs to multicast DNS | Use another internal domain for new networks |

---

## Active Directory

| Problem | Cause | Solution |
|---|---|---|
| Sign-in fails now and then | The clients also have a public DNS server | Use internal servers only |
| Service records of a domain controller are missing | It couldn't register them | `nltest /dsregdns` on that domain controller, then check its DNS servers |
| A name exists on one domain controller only | Replication fails, or the zone exists in two scopes | `repadmin /replsummary`, then compare the [scope](../zones/index.md#replication-in-active-directory) on each server |
| Records of running servers disappear | Scavenging times are too short, or the server can't renew its record | [Check the aging settings](../records/index.md#clean-up-old-records-aging-and-scavenging) |
| A computer can't update its own record | Another account owns the record, often after a new installation or a DHCP change | Remove that one record, then run `ipconfig /registerdns` on the computer |

---

## Changes and copies

| Problem | Cause | Solution |
|---|---|---|
| The old address stays | TTL | Wait until it ends. [Lower it before the next change](../records/index.md#change-an-address-without-an-outage) |
| The secondary server has old data | The serial number wasn't raised, or the transfer is refused | Compare the SOA serial numbers. Check the transfer rules and TCP 53 |
| A new public name doesn't work inside | Split DNS: the internal zone doesn't have it | Add it to the internal zone |
| A delegated zone can't be reached | Missing or old glue records | Correct the addresses in the parent zone |
| A storage name always gives the same node | The load balancing name was added as a fixed record, or is cached | Use a delegation as the vendor says, with the TTL it recommends |

## See also

- [DNS Troubleshooting](index.md)
- [Records](../records/index.md)
- [Zones](../zones/index.md)
