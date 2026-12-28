---
tags:
  - operations
description: "How to check the vSphere network after a change: links, VLANs, VMkernel ports, MTU and VM traffic."
---
# Network Validation Runbook

<div class="kb-summary">
Check the network after VLAN, switch, host or NSX changes, from the cable up to the VM.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

Start at the bottom. If a lower layer is broken, tests higher up only confuse you.

```d2
direction: up

l: "1. Cable and link\nesxcli network nic list"
v: "2. VLAN and\nport group"
k: "3. VMkernel ports\nvmkping"
m: "4. VM traffic\nping, then the app"
n: "5. NSX, if you use it"

l -> v -> k -> m -> n
```

## Before you begin

- **Know what changed,** and which VLANs, hosts and VMs it touches
- **Choose test VMs:** one that is affected and one that isn't
- **Access:** vCenter, SSH to the hosts, and someone from the network team

## Step 1: Links

```bash
esxcli network nic list
```

Every used network card must be **Up**, with the expected speed. Then check **both** uplinks of each switch. One missing uplink doesn't stop traffic, so nobody notices it.

## Step 2: VLAN and port group

- [ ] The VM is on the right port group
- [ ] The VLAN ID is the same in vSphere and on the switch
- [ ] The VLAN is allowed on **every** uplink of **every** host
- [ ] Distributed switch: if its health check is on, look at **Monitor → Health**

**Typical sign of a missing VLAN on one host:** the VM works on host A and loses its network after a move to host B.

## Step 3: VMkernel ports

These carry management, vMotion, vSAN and storage. List them, then test from one host to another:

```bash
esxcli network ip interface ipv4 get
vmkping -I <vmk> -c 3 <other-host-ip>
```

If you use jumbo frames (MTU 9000), test the full size too. `-d` means *don't split the packet*:

```bash
vmkping -I <vmk> -d -s 8972 -c 3 <other-host-ip>
```

For MTU 1500, use `-s 1472`. It's always the MTU minus 28 ([KB 344313](https://knowledge.broadcom.com/external/article/344313)). **If the small ping works and the large one fails, the MTU is wrong somewhere on the way.**

For the separate vMotion network stack, add `-S vmotion`.

## Step 4: VM traffic

From the affected VM **and** from the healthy VM, test in this order:

1. its gateway
2. a VM in the same VLAN, on **another** host
3. a VM in another VLAN
4. a name (DNS)
5. the real application port

The first test that fails shows where to look. Ping can be blocked by a firewall, so test the application too.

## Step 5: NSX

- [ ] Transport nodes and tunnels are up in NSX Manager
- [ ] The segment is connected to the right gateway
- [ ] The distributed firewall allows the traffic
- [ ] Routing to the outside works on the edges

See [NSX troubleshooting](../../products/nsx/troubleshooting/index.md).

## If it's broken after a change

**Undo the change first**, then look for the cause. Be careful with the management network: a mistake can cut the host off from vCenter. Have the remote console ready.

## Verify

- [ ] All links are up on all hosts
- [ ] `vmkping` works for every VMkernel network, with the full MTU
- [ ] Test VMs work on **each** host, not only on one
- [ ] vSAN health and the cluster have no new alarms

## See also

- [Decision tree: network](../../reference/quick-reference/decision-tree-network.md)
- [Network inventory](../../reference/inventory/network-inventory.md)
- [Runbooks](index.md)
