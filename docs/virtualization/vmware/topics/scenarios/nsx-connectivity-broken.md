---
tags:
  - scenarios
  - vmware
  - nsx
description: "VMs on NSX segments cannot reach each other or the outside: find the layer that fails with Traceflow, TEP tests and edge checks."
---
# NSX Connectivity Broken

<div class="kb-summary">
VMs on NSX networks can't talk. Find out which traffic fails, run Traceflow, then check only the layer it points to.

*Applies to: NSX 4.x, checked against Broadcom's NSX guides and support articles*
</div>

```d2
direction: down

a: "VMs can't connect"
b: "Which traffic fails?" {shape: diamond}
c: "VM to VM"
d: "In or out of NSX"
t: "Run Traceflow"
r: "Where does it stop?" {shape: diamond}
f: "Firewall rule:\nsee the DFW page"
h: "Between hosts:\ntest the tunnels"
e: "At the edge:\ncheck routing and BGP"
g: "Delivered:\ncheck inside the VM"

a -> b
b -> c
b -> d
c -> t
d -> t
t -> r
r -> f: dropped by a rule
r -> h: never arrives
r -> e: edge or gateway
r -> g: delivered
```

## Step 1: Find the pattern

Get one exact example: **source VM, destination, port and time**. Then compare:

| What fails | Look at |
|---|---|
| Two VMs on **different** hosts, but fine on the **same** host | Tunnels between hosts (step 3) |
| Two VMs, even on the same host | Firewall, segment or the VM itself (step 2) |
| Everything in and out, VM to VM is fine | Edge nodes and routing (step 4) |
| One VM only | Its network adapter, segment, IP address and firewall rules |
| Large transfers hang, small ones work | MTU (step 3) |

Also ask what changed: firewall rules, switch ports, VLANs, host upgrades. Look at **NSX Manager → Alarms** too.

## Step 2: Run Traceflow

**NSX Manager → Plan & Troubleshoot → Traceflow.** Choose the source VM, the destination, and the **real protocol and port**. It sends a test packet, and shows where the packet stops. It also works for a destination outside NSX ([KB 381235](https://knowledge.broadcom.com/external/article/381235)).

| Result | Meaning |
|---|---|
| **Dropped**, reason `FW_RULE` | A firewall rule blocked it. The result gives the rule ID ([KB 441571](https://knowledge.broadcom.com/external/article/441571)). Go to [DFW blocking traffic](nsx-dfw-blocking-application-traffic.md) |
| Leaves the first host, never arrives | Tunnel problem. Go to step 3 |
| Stops at a Tier-0 or Tier-1 gateway | Routing. Go to step 4 |
| **Delivered** | NSX passed the test packet. Check the VM's own firewall, IP settings and app |

## Step 3: Test the tunnels between hosts

NSX wraps VM traffic and sends it between *tunnel endpoints* (TEPs). On the source ESXi host, list the tunnels that are down:

```bash
nsxdp-cli bfd sessions list | grep down
esxcli network ip interface ipv4 get
```

Then ping the other host's TEP. **TEPs use their own network stack**, so `-S vxlan` is required. Without it, the test uses the wrong network:

```bash
# Small packet: is there a path at all?
vmkping -S vxlan -I vmk10 <remote-tep-ip>

# Large packet, no splitting: is the MTU big enough? (1572 + 28 = 1600)
vmkping -S vxlan -I vmk10 -d -s 1572 <remote-tep-ip>
```

`vmk10` is typical for the first TEP. A host with two TEPs also has `vmk11`: test both.

| Small ping | Large ping | Cause |
|---|---|---|
| Fails | Fails | VLAN, switch port or routing between the TEP networks |
| Works | Fails | A device on the path has too small an **MTU**. It must be at least 1600 everywhere, and 1700 is recommended ([MTU guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/advanced-network-management/administration-guide/transport-zones-and-transport-nodes/mtu-guidance.html)) |
| Works | Works | The path is fine. If the tunnel is still down, check that UDP **6081**, **3784**, **3785** and **4784** are open ([KB 455157](https://knowledge.broadcom.com/external/article/455157)) |

A host that has **no VMs on overlay segments has no active tunnels**. That's normal ([KB 379112](https://knowledge.broadcom.com/external/article/379112)).

## Step 4: Check the edge and routing

For traffic in and out, log in to the edge node's command line as `admin`:

```text
get edge-cluster status
get logical-routers
vrf <number of the Tier-0 service router>
get bgp neighbor summary
get route
```

**The VRF numbers are different on every edge.** Always read them from `get logical-routers`. If a BGP neighbor isn't `Estab`, go to [Edge failure and BGP down](nsx-edge-failure-bgp-down.md).

If routing looks fine, check in NSX Manager that the segment is connected to the right gateway, and that the Tier-1 gateway **advertises** its connected segments.

!!! danger "Don't do this"
    - **Don't turn off the firewall for everyone** to test. Traceflow tells you which rule it is.
    - **Don't restart edge nodes or managers to see if it helps.** You could cut off the traffic that still works.
    - **Don't uninstall NSX from a host** that runs VMs on NSX segments.

## Verify

- [ ] Traceflow shows **Delivered**, in both directions
- [ ] The large ping works between the TEPs, if tunnels were the cause
- [ ] The app owner confirms with real traffic
- [ ] The NSX alarms are cleared

## Prevent it

- Set the same MTU on every switch and router between hosts and edges, and test it after every network change
- Send NSX alarms to the people on call
- Keep saved Traceflow examples for important apps, so you know what "good" looks like

## See also

- [NSX Common Issues](../../products/nsx/troubleshooting/common-issues.md)
- [NSX Diagnostics](../../products/nsx/troubleshooting/diagnostics.md)
- [Host preparation failed](nsx-transport-node-prep-failed.md)
- [Scenarios](index.md)
