---
tags:
  - scenarios
  - vmware
  - nsx
description: "Traffic in and out of NSX stops: check the edge nodes, the BGP sessions and the physical network, and know when an edge fails over."
---
# NSX Edge Failure and BGP Down

<div class="kb-summary">
Traffic in and out of NSX is down. Check the edge nodes, then BGP, then the physical switch.

*Applies to: NSX 4.x, checked against Broadcom's NSX guides and support articles*
</div>

*Edge nodes* connect NSX to the physical network. They exchange routes with the physical routers using *BGP*. If BGP is down on every edge, nothing gets in or out. Traffic between VMs inside NSX can still work.

```d2
direction: down

a: "No traffic in or out"
b: "Edge node status" {shape: diamond}
c: "Edge is down: check its VM,\nhost and tunnels"
d: "BGP neighbor state" {shape: diamond}
e: "Can the edge ping\nthe router?" {shape: diamond}
f: "VLAN, switch port,\nIP address"
g: "AS number, password,\ntimers or port 179"
h: "BGP is up: check\nthe routes and firewall"

a -> b
b -> c: down
b -> d: up
d -> e: not established
d -> h: established
e -> f: no
e -> g: yes
```

## Step 1: How much is down?

| What you see | Likely cause |
|---|---|
| Everything in and out is down | All edges, all BGP sessions, or the physical routers |
| Some apps only | One gateway, one edge, or a firewall rule |
| It was down for a short time, then came back | An edge failed over |

In NSX Manager, look at **Alarms** and **System → Fabric → Nodes → Edge Transport Nodes**.

## Step 2: Check the edge node

Log in to each edge's command line as `admin`:

```text
get edge-cluster status
get edge-cluster history state
get bfd-sessions
```

If the status is `Down`, the output gives a reason ([KB 422576](https://knowledge.broadcom.com/external/article/422576)). For example:

| Reason | What to do |
|---|---|
| `VTEP device down` | All tunnel network cards of the edge are down. Check its port groups, VLANs and host uplinks |
| Maintenance mode | Someone put it there. Ask why before you change it |

If you can't log in, open the edge VM in vCenter. Is it powered on? Does its host work? Is the host short of CPU?

## Step 3: Check BGP

```text
get logical-routers
vrf <number of the Tier-0 service router>
get bgp neighbor summary
get bgp neighbor <router-ip>
```

In NSX Manager, you can see the same in **Networking → Tier-0 Gateways → ⋮ → Generate BGP Summary** ([KB 339392](https://knowledge.broadcom.com/external/article/339392)).

| State | Meaning |
|---|---|
| `Estab` | The session is up. Go to step 5 |
| `Idle`, `Connect` or `Active` | There is no connection to the router. Test the path |
| `OpenSent` or `OpenConfirm` | They can connect, but don't agree. Compare the settings |

## Step 4: Test the path to the router

Stay in the same VRF:

```text
get interfaces
get route <router-ip>
ping <router-ip>
```

**If the ping fails**, check with the network team ([KB 450574](https://knowledge.broadcom.com/external/article/450574)):

- Is the edge uplink VLAN allowed on the switch port of **every** host that can run the edge?
- Does the VLAN in NSX match the switch? Is it tagged twice, or not at all?
- Are the IP address and subnet mask right on both sides?

**If the ping works**, compare the BGP settings on both sides: AS numbers, neighbor address, password and timers. Check that **TCP port 179** isn't blocked. If BFD is used, both sides need it.

## Step 5: BGP is up, but traffic still fails

- `get route` in the Tier-0 VRF: is there a default route, or a route to the destination?
- Ask the network team if they receive the NSX routes
- Check **route redistribution** on the Tier-0, and the route advertisement on the Tier-1
- Check the **gateway firewall**, then run Traceflow

## When does an edge fail over?

**Losing one network isn't always enough** ([KB 376948](https://knowledge.broadcom.com/external/article/376948)):

| What the edge loses | Fails over? |
|---|---|
| Only the management network | No |
| Only the tunnel network | No |
| Management **and** tunnel network | Yes |
| **All** BGP or OSPF neighbors on **all** uplinks | Yes |
| Some BGP neighbors | No |

BGP neighbors that are only reachable through a VPN tunnel don't count.

With active/standby and *preemptive* failover, traffic moves back when the first edge returns. The standby edge then **drops its BGP sessions for 30 seconds**. That's expected ([KB 392361](https://knowledge.broadcom.com/external/article/392361)), but can cause another short interruption.

!!! danger "Don't do this"
    - **Don't restart all edges at once.** Work on one, and only when another one is healthy and carries traffic.
    - **Don't change BGP settings on both sides at the same time.** You won't know what fixed it.
    - **Don't delete an edge node to "clean up".** Open a support case first.

## Verify

- [ ] Every expected BGP neighbor is `Estab`, on **every** edge
- [ ] `get edge-cluster status` shows each edge up
- [ ] A test from outside reaches an app, and a VM can reach the outside
- [ ] The cause is written down, not only "failover fixed it"

## Prevent it

- Run the edges on different hosts, with a DRS anti-affinity rule
- Connect them to two physical routers
- Send alarms for BGP, edge status and tunnels to the people on call
- Test failover in a maintenance window

## See also

- [NSX connectivity broken](nsx-connectivity-broken.md)
- [NSX Procedures: edge maintenance mode](../../products/nsx/operations/procedures.md#put-an-edge-node-into-maintenance-mode)
- [NSX Diagnostics](../../products/nsx/troubleshooting/diagnostics.md)
- [Scenarios](index.md)
