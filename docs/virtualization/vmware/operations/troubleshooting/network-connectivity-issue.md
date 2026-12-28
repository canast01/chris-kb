---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "A VM or host has no network, packets get lost, or vMotion fails: test from the VM outwards."
---
# Network Connectivity Issues

<div class="kb-summary">
A VM or host has no network, packets get lost, or vMotion fails. Test step by step.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Who has no network?" {shape: diamond}
b: "One VM"
c: "All VMs on\none host"
d: "All VMs in\none VLAN"
b1: "Network card, guest\nor firewall rule"
c1: "Uplink, or VLAN is\nmissing on this host"
d1: "Switch, gateway\nor a change"

a -> b -> b1
a -> c -> c1
a -> d -> d1
```

## Before you begin

- **Ask what changed:** switch, VLAN, firewall, host or VM
- **Find a VM that works** in the same VLAN, to compare
- **Access:** vCenter, SSH to the host, someone from the network team, and the remote console if you touch the management network

## A VM has no network

Follow the order. The first test that fails shows where to look ([KB 324542](https://knowledge.broadcom.com/external/article/324542)):

1. **Is the card connected?**

    ```powershell
    Get-VM '<vm>' | Get-NetworkAdapter | Select-Object Name, Type, NetworkName, ConnectionState
    ```

2. **In the guest:** is the address right? Can it ping its gateway?
3. **Same host, same port group:** can it ping another VM there?
4. **Another host, same VLAN:** if this fails, the VLAN or an uplink is the problem.
5. **Another VLAN:** if only this fails, look at routing or the firewall.

**It broke after a move to another host?** Then the VLAN is probably missing on that host's switch ports.

Check on the host:

```bash
esxcli network vm list
esxcli network nic list
esxcli network vswitch standard portgroup list
esxcli network vswitch dvs vmware list
```

Two VMs with the same address or the same MAC cause drops that come and go. This happens when a clone runs next to its original.

## vMotion fails

Read the task error first. It often names the reason: a connected ISO, a local disk, or a different processor.

If it's the network, test from the source host to the **vMotion address** of the other host ([KB 344313](https://knowledge.broadcom.com/external/article/344313)):

```bash
esxcli network ip interface list
esxcli network ip interface tag get -i <vmk>
vmkping -I <vmk> -d -s 1472 -c 3 <other-host-vmotion-ip>
nc -zv <other-host-vmotion-ip> 8000
```

- With MTU 9000, use `-s 8972`
- With the separate vMotion network stack, add `-S vmotion`
- The small ping works and the large one fails? The MTU is wrong somewhere on the way
- Port 8000 must be open ([KB 376473](https://knowledge.broadcom.com/external/article/376473))

Jumbo frames aren't required for vMotion. The MTU must only be the **same** everywhere.

## A host lost its management network

Go to [Host Disconnected](host-disconnected.md#management-network-is-down).

## Packets get lost

```bash
esxcli network nic stats get -n <vmnic>
```

Run it twice, some minutes apart. **Only counters that grow matter** ([KB 341594](https://knowledge.broadcom.com/external/article/341594)).

| Counter that grows | Usual cause |
|---|---|
| `Receive CRC errors` | Cable, optical module or switch port ([KB 391678](https://knowledge.broadcom.com/external/article/391678)) |
| `Receive packets dropped` | The host can't take the packets fast enough. Check its CPU load |
| Nothing grows, but packets get lost | Look at the switch, the firewall or the guest |

Speed and duplex: use *auto* on **both** sides, or the same fixed values on both.

!!! warning "Load balancing by IP hash"
    *Route based on IP hash* works only if the switch ports form a matching EtherChannel. A standard switch doesn't support LACP ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)). If only one side is changed, VMs lose their network.

## NSX

1. **System → Fabric → Hosts:** every host must be **Up**.
2. Is the VM's segment connected to the right gateway?
3. Does the distributed firewall allow the traffic?
4. Do the edges and their routing work?

Steps: [NSX troubleshooting](../../products/nsx/troubleshooting/index.md).

## Verify

- [ ] The VM reaches its gateway, DNS and the application
- [ ] It also works on **another** host
- [ ] Error counters don't grow any more
- [ ] vMotion works in both directions

## See also

- [Network Validation Runbook](../runbooks/network-validation.md)
- [Decision tree: network](../../reference/quick-reference/decision-tree-network.md)
- [Virtualization Troubleshooting](index.md)
