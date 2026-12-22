---
tags:
  - networking
description: "Plan and create DHCP scopes on Windows Server: ranges, exclusions, relays for other subnets, making a scope bigger, and superscopes."
---
# DHCP Scopes

<div class="kb-summary">
A scope is the range of addresses for one subnet, with its lease time and options.

*Applies to: Windows Server 2016 to 2025 with the DHCP Server role*
</div>

---

## Plan

Example for `192.168.10.0/24`:

| Addresses | Use |
|---|---|
| .1 to .9 | Gateway and network devices, **outside** the range |
| .10 to .49 | Servers with fixed addresses, **outside** the range |
| .50 to .99 | Reservations: printers, cameras |
| .100 to .254 | Everyone else |

If fixed addresses are never in the range, you don't need exclusions. Keep at least 20% free on a normal day.

---

## Create a scope

```powershell
# In a domain, a new DHCP server must be authorized once
Add-DhcpServerInDC -DnsName dhcp01.corp.example.com

# Create it switched off, so nobody gets an address yet
Add-DhcpServerv4Scope -Name "Office floor 1" -StartRange 192.168.10.50 -EndRange 192.168.10.254 `
  -SubnetMask 255.255.255.0 -LeaseDuration 8.00:00:00 -State InActive

# Gateway, DNS servers, domain
Set-DhcpServerv4OptionValue -ScopeId 192.168.10.0 -Router 192.168.10.1 `
  -DnsServer 192.0.2.53, 192.0.2.54 -DnsDomain "corp.example.com"

# Keep .50 to .99 for reservations
Add-DhcpServerv4ExclusionRange -ScopeId 192.168.10.0 -StartRange 192.168.10.50 -EndRange 192.168.10.99

# Check, then switch it on
Get-DhcpServerv4OptionValue -ScopeId 192.168.10.0
Set-DhcpServerv4Scope -ScopeId 192.168.10.0 -State Active
```

Reservations also work inside an exclusion range.

---

## Relay for other subnets

The router or switch takes the broadcast and sends it to the DHCP server. It writes its own address into the request. The server uses this address to choose the scope.

```d2
direction: right

c: "Client\n192.168.10.0/24"
r: "Router\n192.168.10.1"
s: "DHCP server\n192.0.2.67"

c -> r: "broadcast"
r -> s: "direct, with\n'from 192.168.10.1'"
s -> r: "address from\nscope 192.168.10.0"
r -> c
```

```text
! Cisco IOS, on the interface of the CLIENT subnet. With failover, add both servers
interface Vlan10
 ip helper-address 192.0.2.67
 ip helper-address 192.0.2.68
```

Allow UDP port 67 in both directions between the relay and the servers. `ip helper-address` also forwards some other broadcasts, such as TFTP and DNS.

---

## Make a scope bigger

You can move the start or end inside the same subnet:

```powershell
Set-DhcpServerv4Scope -ScopeId 192.168.10.0 -StartRange 192.168.10.30 -EndRange 192.168.10.254
```

You **can't change the subnet mask**. For a bigger subnet, plan a new scope: export, remove, create it again, and change the router and all devices with fixed addresses. It's often easier to add a second VLAN.

With failover, [copy the change](../failover/index.md#copy-changes-to-the-partner) to the partner.

---

## Superscope

A superscope joins several scopes for one physical network with more than one subnet.

```powershell
Add-DhcpServerv4Superscope -SuperscopeName "Building A" -ScopeId 192.168.10.0, 192.168.11.0
Get-DhcpServerv4Superscope
```

It's a workaround. All devices share one broadcast domain, and traffic between the two subnets goes through the router. Separate VLANs are better.

---

## Common problems

| Problem | Cause |
|---|---|
| Free addresses, but clients get none | The scope is off, the server isn't authorized, or exclusions cover the whole range |
| Clients in one subnet get nothing | No relay, wrong server address in it, or a firewall |
| Clients get addresses from the wrong subnet | Wrong VLAN on the port, or a superscope |

---

## Sources

- Microsoft: [Add-DhcpServerv4Scope](https://learn.microsoft.com/powershell/module/dhcpserver/add-dhcpserverv4scope) and [Set-DhcpServerv4Scope](https://learn.microsoft.com/powershell/module/dhcpserver/set-dhcpserverv4scope)

## See also

- [Options](../options/index.md)
- [Failover](../failover/index.md)
