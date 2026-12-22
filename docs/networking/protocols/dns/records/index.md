---
tags:
  - networking
description: "Manage DNS records on Windows DNS Server: rules for each type, PowerShell commands, change an address without an outage, dynamic updates, and scavenging."
---
# DNS Records

<div class="kb-summary">
Add, change and remove DNS records safely, and let Windows clean up the old ones that computers registered themselves.

*Applies to: Windows Server 2019 to 2025 with the DNS Server role. The rules for records apply everywhere*
</div>

---

## Rules that prevent trouble

- A **CNAME can't share its name** with any other record. So it isn't allowed at the top of a zone, such as `example.com` itself. Use an A record, or the ALIAS function of your DNS provider.
- MX, NS and SRV records must point to a name with an A or AAAA record, **not to a CNAME**.
- Add a **PTR** record for servers. Mail servers, Kerberos and many logs use it.
- In zone files, end full names with a dot. Without it, the zone's name is added again.

---

## Commands

```powershell
# Look first
Get-DnsServerResourceRecord -ZoneName "corp.example.com" -Name "web01"

# Address, together with its reverse record. The reverse zone must exist
Add-DnsServerResourceRecordA -ZoneName "corp.example.com" -Name "web01" `
  -IPv4Address "192.168.10.100" -TimeToLive 01:00:00 -CreatePtr

# Alias
Add-DnsServerResourceRecordCName -ZoneName "corp.example.com" -Name "www" `
  -HostNameAlias "web01.corp.example.com"

# Mail server
Add-DnsServerResourceRecordMX -ZoneName "corp.example.com" -Name "." `
  -MailExchange "mail.corp.example.com" -Preference 10

# Remove one record. It shows what it would do first
Remove-DnsServerResourceRecord -ZoneName "corp.example.com" -RRType A -Name "web01" `
  -RecordData "192.168.10.100" -WhatIf
```

Always give `-RecordData` when you remove a record. Without it, **all** records of that type with that name go away. Remove `-WhatIf` when the output is right.

---

## Change an address without an outage

```d2
direction: right

a: "Lower the TTL\nto 5 minutes"
b: "Wait as long as\nthe OLD TTL"
c: "Change the address\nKeep the old server running"
d: "Check from\nseveral places"
e: "Raise the TTL\nand stop the old server"

a -> b -> c -> d -> e
```

The second step is the one people skip. Until the old TTL ends, others may still use the old answer with its long time.

---

## Dynamic updates

Windows computers and DHCP servers can register names themselves.

```powershell
# Only members of the domain may change records. Needs an AD-integrated zone
Set-DnsServerPrimaryZone -Name "corp.example.com" -DynamicUpdate Secure

# On a client: register again
Register-DnsClient
```

Avoid `NonsecureAndSecure`. With it, any computer on the network can take over a name.

---

## Clean up old records (aging and scavenging)

A record is only removed if **all four** are true:

1. Scavenging is on for the **server**
2. Aging is on for the **zone**
3. The record has a **timestamp**, so it was registered dynamically
4. Its timestamp is older than the no-refresh time plus the refresh time

Records that you add by hand have no timestamp. They're **never** scavenged, so you have to remove them yourself.

```powershell
# 1. Zone: 7 + 7 days, and only one server may clean up
Set-DnsServerZoneAging -Name "corp.example.com" -Aging $true `
  -NoRefreshInterval 7.00:00:00 -RefreshInterval 7.00:00:00 -ScavengeServers 192.0.2.53

# 2. Which records have a timestamp? Do important servers have one?
Get-DnsServerResourceRecord -ZoneName "corp.example.com" -RRType A |
  Where-Object Timestamp | Sort-Object Timestamp | Select-Object HostName, Timestamp

# 3. Then switch it on for that one server
Set-DnsServerScavenging -ScavengingState $true -ScavengingInterval 7.00:00:00
```

!!! warning "Scavenging can delete records that are still needed"
    Export the zone first with `Export-DnsServerZone`, and check the list from step 2. Together, both times should be longer than one day and not longer than your DHCP lease. Check that Active Directory replication works. Event **2501** in the DNS log shows how many records were removed.

---

## Sources

- Microsoft: [aging and scavenging](https://learn.microsoft.com/windows-server/networking/dns/aging-scavenging) and [how to configure it](https://learn.microsoft.com/windows-server/networking/dns/configure-aging-scavenging)
- Microsoft: [DnsServer cmdlets](https://learn.microsoft.com/powershell/module/dnsserver/)

## See also

- [Zones](../zones/index.md)
- [Lookups](../lookups/index.md)
