---
tags:
  - networking
description: "DHCP options on Windows Server: common option numbers, which level wins, commands, network boot for BIOS and UEFI, and vendor options for phones."
---
# DHCP Options

<div class="kb-summary">
Options tell a device more than its address: gateway, DNS servers, domain, and where to boot from.

*Applies to: Windows Server 2016 to 2025 with the DHCP Server role. The option numbers are the same everywhere*
</div>

---

## Common options

| Number | Content | Example |
|---|---|---|
| 3 | Gateway | `192.168.10.1` |
| 6 | DNS servers. In a domain, **internal ones only** | `192.0.2.53, 192.0.2.54` |
| 15 | Domain name | `corp.example.com` |
| 42 | Time servers | `192.0.2.123` |
| 43 | Vendor information, such as the address of a controller | Depends on the vendor |
| 51 | Lease time | The scope sets it. Don't set it as an option |
| 60 | What kind of device it is, sent by the client | |
| 66, 67 | Boot server and boot file | See below |
| 119 | List of search domains | |
| 121 | Extra routes | |

---

## Which value wins?

```d2
direction: right

s: "Server\nall scopes"
c: "Scope\none subnet"
p: "Policy\nsome devices"
r: "Reservation\none device"

s -> c -> p -> r: "more specific wins"
```

Set DNS servers and the domain at the **server** level, and the gateway for each **scope**.

```powershell
# Server level
Set-DhcpServerv4OptionValue -DnsServer 192.0.2.53, 192.0.2.54 -DnsDomain "corp.example.com"

# Scope level
Set-DhcpServerv4OptionValue -ScopeId 192.168.10.0 -Router 192.168.10.1

# Look at each level
Get-DhcpServerv4OptionValue
Get-DhcpServerv4OptionValue -ScopeId 192.168.10.0
Get-DhcpServerv4OptionValue -ReservedIP 192.168.10.60

# Remove a value from the scope, so the server's value counts again
Remove-DhcpServerv4OptionValue -ScopeId 192.168.10.0 -OptionId 6
```

Devices get new values at their next renewal, not at once.

---

## Network boot (PXE)

BIOS and UEFI computers need **different boot files**, but options 66 and 67 hold only one. So there are two ways:

1. **Better:** add the boot server as a second relay address on the router (`ip helper-address`). It answers with the right file for each computer. Don't set options 66 and 67 then.
2. If you must use options, create a DHCP **policy** for each type of computer. It checks the vendor class: `PXEClient:Arch:00000` is BIOS, and `PXEClient:Arch:00007` is UEFI with 64 bits.

For Configuration Manager and Windows Deployment Services, Microsoft only supports the first way.

---

## Phones and access points

They usually need option 43 or 150 to find their controller. The format is different for each vendor, so copy it from the vendor's guide. A policy with the device's vendor class keeps the option away from normal computers.

```powershell
# Which vendor classes does the server know?
Get-DhcpServerv4Class -Type Vendor
```

To see what the device really sends in option 60, record its request with Wireshark or `tcpdump -v`.

---

## Common problems

| Problem | Cause |
|---|---|
| Some clients have old DNS servers | They haven't renewed yet, or their scope has its own value |
| Right on the server, wrong on the client | A foreign DHCP server answers, or the value is set by hand on the client |
| Different values from time to time | The two failover servers have different settings. [Copy them](../failover/index.md#copy-changes-to-the-partner). **Server options aren't copied** |

---

## Sources

- Microsoft: [Set-DhcpServerv4OptionValue](https://learn.microsoft.com/powershell/module/dhcpserver/set-dhcpserverv4optionvalue)
- Microsoft: [PXE boot and DHCP options](https://learn.microsoft.com/troubleshoot/mem/configmgr/os-deployment/boot-from-pxe-server)
- IANA: [list of DHCP options](https://www.iana.org/assignments/bootp-dhcp-parameters/)

## See also

- [Scopes](../scopes/index.md)
- [Reservations](../reservations/index.md)
