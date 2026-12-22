---
tags:
  - networking
description: "Work with DHCP leases on Windows Server: find a device by MAC address or name, free addresses in a full scope, back up the server and move it."
---
# DHCP Leases

<div class="kb-summary">
A lease says which device has which address, and until when. Use it to find devices, and to see why a scope is full.

*Applies to: Windows Server 2016 to 2025 with the DHCP Server role*
</div>

```d2
direction: right

o: "Offered"
a: "Active"
e: "Expired"
f: "Free again"
d: "Declined\nsomeone else uses it"

o -> a: "client accepts"
a -> a: "renewed at 50%"
a -> e: "not renewed"
e -> f: "after a grace period"
o -> d: "client finds a conflict"
```

---

## Find a device

```powershell
# By MAC address or name, in all scopes
Get-DhcpServerv4Scope | Get-DhcpServerv4Lease |
  Where-Object { $_.ClientId -eq "00-11-22-33-44-55" -or $_.HostName -like "pc042*" } |
  Select-Object IPAddress, ClientId, HostName, AddressState, LeaseExpiryTime

# By address
Get-DhcpServerv4Lease -IPAddress 192.168.10.55
```

Phones and laptops often use a **random MAC address** on Wi-Fi, so one device can have several leases.

---

## The scope is full

```powershell
Get-DhcpServerv4ScopeStatistics -ScopeId 192.168.10.0
Get-DhcpServerv4Lease -ScopeId 192.168.10.0 -AllLeases | Group-Object AddressState
Get-DhcpServerv4Lease -ScopeId 192.168.10.0 -BadLeases
```

| You see | Reason | Do this |
|---|---|---|
| Many active leases of devices that are gone | The lease is too long for this network | **Shorten** the lease. It works for each device from its next renewal |
| Many declined or `BAD_ADDRESS` entries | Fixed addresses inside the range, or a foreign DHCP server | Find the devices, add exclusions, then remove the entries |
| Hundreds of new leases from unknown devices | An attack or a faulty device | Find the switch port. DHCP snooping and port security limit it |
| Really that many devices | The subnet is too small | Make the range bigger or add a VLAN |

```powershell
# Shorter lease
Set-DhcpServerv4Scope -ScopeId 192.168.10.0 -LeaseDuration 1.00:00:00

# After you found the cause: remove the bad entries
Get-DhcpServerv4Lease -ScopeId 192.168.10.0 -BadLeases | Remove-DhcpServerv4Lease
```

!!! warning "Don't remove active leases"
    The device doesn't know about it and keeps using the address. If the server gives it to someone else, you have a conflict.

The server can ping an address before it offers it: `Set-DhcpServerSetting -ConflictDetectionAttempts 1`. It helps for a while, but makes each new lease slower.

---

## Back up and move

```powershell
# Save everything, with leases
Export-DhcpServer -File C:\Backup\dhcp.xml -Leases

# On the new server. It saves its own database first
Import-DhcpServer -File C:\Backup\dhcp.xml -BackupPath C:\Backup\dhcp-before -Leases
```

**Move without conflicts:** stop the old service, export, import, start the new one, then change the relays. If both servers give out the same range without failover, two devices can get the same address.

---

## Compare the database

If the console and the database don't agree, look at the differences first:

```powershell
# Without -Force, it asks before it repairs anything
Repair-DhcpServerv4IPRecord -ScopeId 192.168.10.0 -ReportOnly
```

---

## Old names in DNS

If the DHCP server registers names for its clients, it should also remove them when the lease ends:

```powershell
Get-DhcpServerv4DnsSetting
```

Check `DeleteDnsRROnLeaseExpiry`. The rest is done by [scavenging in DNS](../../dns/records/index.md#clean-up-old-records-aging-and-scavenging).

---

## Sources

- Microsoft: [Get-DhcpServerv4Lease](https://learn.microsoft.com/powershell/module/dhcpserver/get-dhcpserverv4lease), [Export-DhcpServer](https://learn.microsoft.com/powershell/module/dhcpserver/export-dhcpserver) and [Repair-DhcpServerv4IPRecord](https://learn.microsoft.com/powershell/module/dhcpserver/repair-dhcpserverv4iprecord)

## See also

- [Reservations](../reservations/index.md)
- [Scopes](../scopes/index.md)
