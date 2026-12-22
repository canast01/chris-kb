---
tags:
  - networking
description: "DHCP reservations on Windows Server: give a device the same address every time, turn a lease into a reservation, import many from a file, and avoid conflicts."
---
# DHCP Reservations

<div class="kb-summary">
With a reservation, a device always gets the same address, but you still manage it in one place. It's good for printers, cameras and phones.

*Applies to: Windows Server 2016 to 2025 with the DHCP Server role*
</div>

---

## Reservation or fixed address?

```d2
direction: down

q: "Must the device work even if\nDHCP is down for days?" {shape: diamond}
f: "Fixed address, outside the range\nDNS servers, domain controllers, gateways"
r: "Must others find it\nat the same address?" {shape: diamond}
y: "Reservation"
n: "Normal lease, and use its name"

q -> f: "Yes"
q -> r: "No"
r -> y: "Yes"
r -> n: "No"
```

---

## Commands

```powershell
# New reservation
Add-DhcpServerv4Reservation -ScopeId 192.168.10.0 -IPAddress 192.168.10.60 `
  -ClientId "00-1A-2B-3C-4D-5E" -Name "printer-floor2" -Description "Copy room"

# Turn the lease that a device has now into a reservation
Get-DhcpServerv4Lease -IPAddress 192.168.10.155 | Add-DhcpServerv4Reservation

# List and remove
Get-DhcpServerv4Reservation -ScopeId 192.168.10.0
Remove-DhcpServerv4Reservation -IPAddress 192.168.10.60
```

The device gets its new address at the next renewal. To speed it up, restart it or unplug its network cable for a moment.

**Many at once:** the file needs the columns `ScopeId,IPAddress,ClientId,Name,Description`.

```powershell
Import-Csv C:\Temp\reservations.csv | Add-DhcpServerv4Reservation -WhatIf
```

Check the output, then run it again without `-WhatIf`.

With failover, a reservation must exist on both servers. [Copy the change](../failover/index.md#copy-changes-to-the-partner), or a renewal at the partner gives another address.

---

## Own options for one device

```powershell
Set-DhcpServerv4OptionValue -ReservedIP 192.168.10.60 -DnsServer 192.0.2.60
Get-DhcpServerv4OptionValue -ReservedIP 192.168.10.60
```

---

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| The device gets another address | Wrong MAC address: Wi-Fi instead of cable, a docking station, or a random one | Look at its current [lease](../leases/index.md#find-a-device) and compare |
| The address is in use | Another device still has the lease | Choose another address, or wait until the lease ends |
| It worked until the hardware was replaced | New network card, new MAC address | Change the reservation |
| A computer gets another address during network boot | The boot program sends another client ID than Windows | Use a normal lease for booting |

---

## Sources

- Microsoft: [Add-DhcpServerv4Reservation](https://learn.microsoft.com/powershell/module/dhcpserver/add-dhcpserverv4reservation)

## See also

- [Leases](../leases/index.md)
- [Options](../options/index.md)
