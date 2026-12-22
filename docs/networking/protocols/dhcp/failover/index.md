---
tags:
  - networking
description: "DHCP failover on Windows Server: load balance or hot standby, setup, copying changes to the partner, what each state means, and a server that's lost."
---
# DHCP Failover

<div class="kb-summary">
Two DHCP servers share the same scopes and leases. If one stops, the other goes on. Leases are shared automatically, but **changes to settings aren't**.

*Applies to: Windows Server 2016 to 2025 with the DHCP Server role, IPv4 only*
</div>

---

## Choose a mode

| | Load balance | Hot standby |
|---|---|---|
| **Who answers** | Both, 50% each by default | One. The other only helps if it's gone |
| **Good for** | Two servers at the same site | A branch office with a reserve in the data center |
| **Free addresses** | Shared between both | 5% are reserved for the standby server |

A relationship always has exactly two servers. One server can have several relationships.

---

## Set it up

1. Install and authorize DHCP on both servers. Their clocks must agree.
2. Allow **TCP port 647** between them.
3. The scopes must exist on the **first** server only. The command creates them on the second one.
4. Add both servers to the [relays](../scopes/index.md#relay-for-other-subnets).

```powershell
# It asks for the shared secret, so it isn't stored in the command history
$secret = [System.Net.NetworkCredential]::new('', (Read-Host 'Shared secret' -AsSecureString)).Password

# Load balance
Add-DhcpServerv4Failover -Name "office" -PartnerServer dhcp02.corp.example.com `
  -ScopeId 192.168.10.0 -LoadBalancePercent 50 -MaxClientLeadTime 1:00:00 -SharedSecret $secret

# Or hot standby: this server is the active one
Add-DhcpServerv4Failover -Name "branch" -PartnerServer dhcp02.corp.example.com `
  -ScopeId 192.168.20.0 -ServerRole Active -ReservePercent 5 -SharedSecret $secret

# Another scope for a relationship that exists
Add-DhcpServerv4FailoverScope -Name "office" -ScopeId 192.168.11.0
```

---

## Copy changes to the partner

After **every** change to a scope, reservation, option or policy, run this on the server where you made the change:

```powershell
Invoke-DhcpServerv4FailoverReplication -ScopeId 192.168.10.0
```

!!! warning "It overwrites the settings on the partner"
    Always start it on the server with the right settings. Make changes on the same server every time.

**Options at server level aren't included.** Set them on both servers by hand.

```powershell
# Compare the reservations of both servers. No output means they're equal
Compare-Object `
  (Get-DhcpServerv4Reservation -ComputerName dhcp01 -ScopeId 192.168.10.0) `
  (Get-DhcpServerv4Reservation -ComputerName dhcp02 -ScopeId 192.168.10.0) `
  -Property IPAddress, ClientId
```

---

## States

```d2
direction: right

n: "Normal"
i: "Communication\ninterrupted"
p: "Partner down"
r: "Recover"

n -> i: "partner\ndoesn't answer"
i -> n: "it's back"
i -> p: "you confirm it,\nor the timer ends"
p -> r: "it's back"
r -> n: "after the lead time"
```

| State | Meaning |
|---|---|
| **Normal** | All is well |
| **Communication interrupted** | The partner doesn't answer. Clients can renew, but the server only gives out its **own share** of free addresses |
| **Partner down** | This server takes over **all** addresses after the lead time (1 hour by default) |
| **Recover** | The partner is back and gets the current leases |
| **Potential conflict** | Both thought that they were alone. They compare their leases |

```powershell
Get-DhcpServerv4Failover | Select-Object Name, Mode, State, PartnerServer, ScopeId
```

---

## One server is lost

1. For a short outage, do nothing. "Communication interrupted" is made for that.
2. If it takes longer, or free addresses run out, first make sure that the other server is **really off**. A broken connection between them isn't enough.
3. Then take over everything:

```powershell
Set-DhcpServerv4Failover -Name "office" -PartnerDown
```

!!! danger "Never do this while the partner still works"
    Both servers would then give out the same addresses, and devices would get conflicts. For the same reason, think twice before you set an automatic change with `-StateSwitchInterval`.

**The old server comes back:** start it, wait for the state **Normal**, then copy the settings from the server that kept running.

**It's gone for good:** remove the relationship on the server that's left, then create a new one with the new server.

```powershell
Remove-DhcpServerv4Failover -Name "office" -Force
```

The scopes stay on the server where you run this. Never run it on both.

---

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Always "communication interrupted" | TCP 647 is blocked, or the shared secret or clocks differ | Test the port, then compare time and secret |
| A reservation only works sometimes | It exists on one server only | Copy the settings |
| The relay sends to one server only | The second address is missing | Add it on each client interface |

---

## Sources

- Microsoft: [DHCP failover overview](https://learn.microsoft.com/windows-server/networking/technologies/dhcp/dhcp-failover)
- Microsoft: [Add-DhcpServerv4Failover](https://learn.microsoft.com/powershell/module/dhcpserver/add-dhcpserverv4failover) and [Set-DhcpServerv4Failover](https://learn.microsoft.com/powershell/module/dhcpserver/set-dhcpserverv4failover)

## See also

- [Scopes](../scopes/index.md)
- [Leases](../leases/index.md)
