---
tags:
  - networking
description: "DNS zones on Windows DNS Server and BIND: types, creating them, zone transfers, delegation, replication in Active Directory, and choosing an internal name."
---
# DNS Zones

<div class="kb-summary">
A zone is the part of the name space that a server is responsible for. Decide where it's stored, how it gets to the other servers, and who may copy or change it.

*Applies to: Windows Server 2019 to 2025 with the DNS Server role · BIND 9*
</div>

---

## Types

| Type | What it holds | Use it for |
|---|---|---|
| **Primary** | The zone, which you can change | The source of the data |
| **Primary, AD-integrated** | The same, stored in Active Directory. Every domain controller with DNS can change it | Active Directory domains |
| **Secondary** | A copy that you can't change | A second server outside Active Directory |
| **Stub** | Only the name servers of another zone, kept up to date | Finding another zone whose servers change |
| **Conditional forwarder** | No data, only the servers to ask | Partner or cloud domains |

```d2
direction: right

ad: "Active Directory" {
  d1: "DC 1\ncan change it"
  d2: "DC 2\ncan change it"
  d1 <-> d2: "AD replication"
}
s: "Secondary\nread-only copy"
p: "Parent zone"

ad.d1 -> s: "zone transfer\nTCP 53"
p -> ad: "NS records\n(delegation)"
```

---

## Create a zone

```powershell
# AD-integrated, on all DNS servers of the domain
Add-DnsServerPrimaryZone -Name "corp.example.com" -ReplicationScope Domain -DynamicUpdate Secure

# Reverse zone for 192.168.10.0/24
Add-DnsServerPrimaryZone -NetworkId "192.168.10.0/24" -ReplicationScope Domain -DynamicUpdate Secure

# Secondary zone on another server
Add-DnsServerSecondaryZone -Name "corp.example.com" -ZoneFile "corp.example.com.dns" -MasterServers 192.0.2.53
```

**Name:** use a part of a domain that you own, such as `corp.example.com`. Don't use `.local` for new networks, because it belongs to multicast DNS. For purely private names, `.internal` is reserved.

---

## Replication in Active Directory

| Scope | The zone is on |
|---|---|
| `Domain` | All DNS servers on domain controllers in the domain |
| `Forest` | All DNS servers on domain controllers in the forest |
| `Legacy` | All domain controllers of the domain, even without DNS |
| `Custom` | The ones you choose, with a directory partition |

```powershell
Get-DnsServerZone | Select-Object ZoneName, ZoneType, IsDsIntegrated, ReplicationScope, DynamicUpdate
```

!!! warning "Never create the same zone in two scopes"
    Then some servers have other data than others, and names seem to disappear at random. Look at the scope on every server before you add a zone that "is missing".

---

## Zone transfers

A transfer gives away **every name** in the zone. Allow it only for your secondary servers.

```powershell
# Windows: only these servers, and tell them about changes
Set-DnsServerPrimaryZone -Name "corp.example.com" -SecureSecondaries TransferToSecureServers `
  -SecondaryServers 192.0.2.54 -Notify NotifyServers -NotifyServers 192.0.2.54

# On the secondary: fetch it now
Start-DnsServerZoneTransfer -Name "corp.example.com"
```

```text
# BIND 9, in named.conf. A key is better than an address alone
zone "corp.example.com" {
    type primary;
    file "corp.example.com.zone";
    allow-transfer { key "transfer-key"; };
    also-notify { 192.0.2.54; };
};
```

**Is the copy up to date?** The serial number must be the same on both servers:

```bash
dig @192.0.2.53 corp.example.com SOA +short
dig @192.0.2.54 corp.example.com SOA +short

# From another computer, this must fail
dig @192.0.2.53 corp.example.com AXFR
```

On BIND, **raise the serial number** after each manual change. Otherwise, the secondary servers ignore it. Check the file with `named-checkzone` before you reload it.

---

## Delegation

Delegation hands a part of the zone to other servers. The parent needs the names of those servers, and their addresses if the names are inside the delegated part (**glue records**).

```powershell
Add-DnsServerZoneDelegation -Name "corp.example.com" -ChildZoneName "lab" `
  -NameServer "ns1.lab.corp.example.com" -IPAddress 192.0.2.60

Resolve-DnsName lab.corp.example.com -Type NS -Server 192.0.2.53
```

---

## Sources

- Microsoft: [Add-DnsServerPrimaryZone](https://learn.microsoft.com/powershell/module/dnsserver/add-dnsserverprimaryzone) and [Set-DnsServerPrimaryZone](https://learn.microsoft.com/powershell/module/dnsserver/set-dnsserverprimaryzone)
- [BIND 9 manual](https://bind9.readthedocs.io/en/stable/)

## See also

- [Records](../records/index.md)
- [Forwarders](../forwarders/index.md)
