---
tags:
  - networking
description: "DHCP explained: how a computer gets its address, renewal times, lease lengths, commands for Windows and Linux, and quick help when a client gets no address."
---
# DHCP

<div class="kb-summary">
DHCP gives each device its address, gateway and DNS servers automatically. If it fails, existing devices work until their lease ends, but new ones can't connect.

*Applies to: Windows Server 2016 to 2025 with the DHCP Server role · Kea on Linux · any client*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="scopes/"><strong>Scopes</strong><span>Address ranges, exclusions, relays, and planning a subnet.</span></a>
<a class="kb-card" href="leases/"><strong>Leases</strong><span>Find a device, free addresses, backup and move.</span></a>
<a class="kb-card" href="reservations/"><strong>Reservations</strong><span>The same address for one device, every time.</span></a>
<a class="kb-card" href="options/"><strong>Options</strong><span>Gateway, DNS, network boot and phones.</span></a>
<a class="kb-card" href="failover/"><strong>Failover</strong><span>Two servers, and what to do if one is lost.</span></a>
</div>

## How a device gets an address

```d2
shape: sequence_diagram

c: "Client"
s: "DHCP server"

c -> s: "Discover: is there a server? (broadcast)"
s -> c: "Offer: you can have this address"
c -> s: "Request: I take it (broadcast)"
s -> c: "Ack: it's yours for this long"
c -> s: "At half of the time: Request again (direct)"
s -> c: "Ack: the time starts again"
```

The server listens on UDP port 67, and the client on UDP port 68. A broadcast doesn't cross a router, so other subnets need a [relay](scopes/index.md#relay-for-other-subnets).

**Renewal:** the client asks its server at 50% of the lease time. Without an answer, it asks **any** server at 87.5%. When the lease ends, it stops using the address.

## How long should a lease be?

| Network | Example | Why |
|---|---|---|
| Office computers | 8 days, the Windows default | They survive a long weekend without the server |
| Wi-Fi for staff | 8 to 24 hours | Many devices come and go |
| Guests | 1 to 4 hours | Addresses are free again soon |

A long lease survives server failures. A short lease uses addresses better. Before you change a gateway or DNS server, shorten the lease a few days ahead.

## Everyday commands

```powershell
# Windows Server: scopes, and how full they are
Get-DhcpServerv4Scope
Get-DhcpServerv4ScopeStatistics | Select-Object ScopeId, Free, InUse, PercentageInUse
```

```cmd
rem Windows client. Don't release over a remote connection: you lose it
ipconfig /all
ipconfig /renew
```

```bash
# Linux client
nmcli device show <interface>          # NetworkManager
networkctl status <interface>          # systemd-networkd

# Watch the conversation. -e shows the MAC addresses
sudo tcpdump -ni <interface> -e port 67 or port 68
```

**On Linux servers**, use Kea. The older ISC DHCP server (`dhcpd`) has had no maintenance since the end of 2022.

## Quick help

| Problem | Check |
|---|---|
| Address starts with `169.254` | The client got no answer: service, scope, relay, VLAN of the port |
| No free addresses | [Free some](leases/index.md#the-scope-is-full). **Shorten** the lease, don't extend it |
| Wrong gateway or DNS server | [Which level](options/index.md#which-value-wins) sets the option? Or a foreign DHCP server answers |
| Address conflict | Someone uses a fixed address from the range. Add an exclusion |
| Addresses from an unknown network | A foreign DHCP server, often a small router. Find it with `tcpdump`, and turn on DHCP snooping on the switches |
| Network boot fails | [Boot options](options/index.md#network-boot-pxe) |
| It works in one subnet only | The relay in the other subnet |
