---
tags:
  - internals
  - vmware
search:
  boost: 1.5
description: "vSphere switches, VMkernel adapters, teaming, VLANs, Network I/O Control and the vMotion network stack, with checked commands."
---
# vSphere Networking

<div class="kb-summary">
Which switch and teaming to choose, how to move a host safely, and how to test the network.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Machines, and the host's\nown adapters (vmk)"
p: "Port group:\nVLAN and teaming"
s: "Virtual switch"
n: "Network cards\nvmnic0, vmnic1"
x: "Two physical switches"
a -> p -> s -> n -> x
```

## In Short

- At least **two network cards**, on two physical switches
- A **distributed switch** for clusters, and a VLAN for each kind of traffic
- Teaming: leave the default, or use **physical NIC load**
- MTU 9000 only if **every** device on the way can do it

## Which Switch?

| | Standard (VSS) | Distributed (VDS) |
|---|---|---|
| Settings | On each host | Once, in vCenter |
| License | All | Enterprise Plus, VVF, VCF, and with vSAN |
| LACP, private VLANs, NIOC, mirroring | No | Yes |
| vCenter is down | No change | **Traffic goes on.** You can't change settings |

**Does vCenter run on its own VDS?** Make a spare port group with **ephemeral** binding. With it, you can connect vCenter again from the host ([KB 324492](https://knowledge.broadcom.com/external/article/324492)).

### Move a Host to the Distributed Switch

1. Test the console of the server (iDRAC, iLO).
2. Create the switch and its port groups. Compare the VLAN numbers.
3. Right-click the switch → **Add and Manage Hosts**.
4. Move **one** card. The other stays on the old switch.
5. Move vMotion first, and test it. Then the machines and management.
6. All good? Move the second card. Then the next host.

If the host loses vCenter, vSphere normally puts the old settings back by itself. If not: console of the host → **Restore Standard Switch**.

```bash
esxcli network vswitch standard list
esxcli network vswitch dvs vmware list
# On which switch is each adapter?
esxcli network ip interface list
```

## The Host's Own Adapters

| Service | For |
|---|---|
| Management | vCenter, SSH, HA |
| vMotion | Moving machines |
| vSAN | Storage between hosts |
| Fault Tolerance logging | The second copy |
| Provisioning | Clones and cold moves |
| vSphere Replication | Data going **out** |
| vSphere Replication NFC | Data coming **in** |

iSCSI and NFS have no service to tick. Give vMotion, vSAN and storage **their own adapter and VLAN**.

??? info "Add a vMotion adapter with commands"

    ```bash
    # Names and addresses are examples
    esxcli network ip interface add --interface-name vmk1 --portgroup-name "vMotion-PG"
    esxcli network ip interface ipv4 set --interface-name vmk1 --type static --ipv4 192.0.2.11 --netmask 255.255.255.0
    esxcli network ip interface tag add --interface-name vmk1 --tagname VMotion
    esxcli network ip interface tag get --interface-name vmk1
    ```

    Or in the vSphere Client: host → **Configure → Networking → VMkernel adapters → Add Networking**. Source: [KB 326175](https://knowledge.broadcom.com/external/article/326175).

## Teaming

| Policy | Physical switch | Use it |
|---|---|---|
| **Originating port** | Nothing to do | Default. Good for most |
| **Physical NIC load** | Nothing to do | Best on a VDS. Moves machines when a card is above 75% for 30 seconds |
| Explicit failover order | Nothing to do | One card works, one waits |
| Source MAC | Nothing to do | Rarely |
| **IP hash** | Needs a **static** EtherChannel | Only if you must. If one side is wrong, you lose the network |

LACP works only on a VDS, with a link group (LAG).

- **Detect a failure:** *Link status*. *Beacon probing* needs 3 cards on 3 switches
- **Failback:** choose *No* if a cable goes up and down all the time
- **Notify switches:** leave it on *Yes*

## VLANs

| Setting | VLAN number | Physical port |
|---|---|---|
| No VLAN | 0 | Access |
| **Normal** | 1 to 4094 | Trunk |
| The guest does it | 4095 on VSS, a list on VDS | Trunk |

**Private VLANs** (only VDS) separate machines in the same network:

| Type | Can talk to |
|---|---|
| Promiscuous | Everyone. For the firewall |
| Community | Its own group, and promiscuous |
| **Isolated** | **Only** promiscuous |

## Network I/O Control

It stops one kind of traffic from taking everything. Only on a VDS, and only for traffic that **leaves** the host.

| Setting | Counts |
|---|---|
| **Shares** | Only when the card is full. Machines 100, all others 50 |
| **Reservation** | Always. Together, at most 75% of the slowest card |
| **Limit** | Always, even on an empty card. Avoid it |

Switch → **Configure → Resource Allocation → System Traffic**.

??? info "PowerCLI: show the settings"

    ```powershell
    # -1 means no limit
    $cfg = (Get-VDSwitch "VDS-Production").ExtensionData.Config
    $cfg | Select-Object Name, NetworkResourceManagementEnabled, NetworkResourceControlVersion
    $cfg.InfrastructureTrafficResourceConfig | Select-Object Key,
      @{N='Shares';E={$_.AllocationInfo.Shares.Shares}},
      @{N='ReservationMbps';E={$_.AllocationInfo.Reservation}},
      @{N='LimitMbps';E={$_.AllocationInfo.Limit}}
    ```

## vMotion Through a Router

Then vMotion needs its own gateway. That's what the **vMotion stack** is for.

!!! warning "All hosts the same way"
    When a host has an adapter on this stack, it stops using its other adapters for vMotion. Test with two hosts first.

??? info "Set up the vMotion stack"

    ```bash
    esxcli network ip netstack list
    # Only if "vmotion" is not in the list
    esxcli network ip netstack add --netstack vmotion
    # A new adapter. You can't move an old one
    esxcli network ip interface add --interface-name vmk2 --portgroup-name "vMotion-PG" --netstack vmotion
    esxcli network ip interface ipv4 set --interface-name vmk2 --type static --ipv4 192.0.2.11 --netmask 255.255.255.0
    esxcli network ip route ipv4 add --netstack vmotion --network default --gateway 192.0.2.1
    vmkping -S vmotion -I vmk2 <address-of-other-host>
    ```

    Source: [KB 321012](https://knowledge.broadcom.com/external/article/321012/troubleshooting-vmotion-network-connecti.html).

## Test the Network

```bash
# All cards up, with the right speed?
esxcli network nic list
# Does the other host answer?
vmkping -I vmk1 <address-of-other-host>
# The same with large packets, for MTU 9000
vmkping -I vmk1 -d -s 8972 <address-of-other-host>
```

**Only the small one works?** Then one device on the way has a smaller MTU.

## For the Exam

| Question | Answer |
|---|---|
| vCenter down, what about the VDS? | Traffic goes on |
| IP hash needs | A static EtherChannel |
| LACP, NIOC, private VLANs | Only VDS |
| Isolated port talks to | Only promiscuous |
| Beacon probing needs | 3 uplinks |

## See also

- [vSphere Networking Internals](../vsphere-networking-internals/index.md)
- [Cluster Services](../cluster-services/index.md)
- [vSphere Storage](../vsphere-storage/index.md)
