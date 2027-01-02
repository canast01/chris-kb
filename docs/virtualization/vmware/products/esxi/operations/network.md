---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "Add a VMkernel adapter, a port group with a VLAN, larger packets (MTU 9000), DNS names and firewall rules on an ESXi host."
---
# ESXi — Network Tasks

<div class="kb-summary">
VMkernel adapters, port groups, large packets, DNS and the firewall of a host.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

## Before you begin

- **Access:** *Administrator* on the host in vCenter. For `esxcli`, SSH to the host
- **One host first:** do it there, check it, then do the next
- **Notes:** save what you see before and after
- **A way back in:** the console of the server (iDRAC, iLO) works. A mistake on the management network cuts you off
- **Distributed switch?** Then do most of this [in vCenter](../../vcenter/operations/clusters-and-network.md#make-a-distributed-switch), for all hosts at once

## Add a VMkernel Adapter

The host itself needs one of these for each kind of traffic: management, vMotion, vSAN, storage.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "VMkernel adapter\nvmk1: IP address"
p: "Port group: VLAN"
s: "Virtual switch: MTU"
n: "Network card\nvmnic2"
x: "Physical switch"
v -> p -> s -> n -> x
```

1. Host → **Configure → Networking → VMkernel adapters → Add Networking**.
2. Choose *VMkernel Network Adapter*, then the port group.
3. Select the **service**, for example vMotion. Use one adapter for one kind of traffic.
4. Enter the IP address, then *Finish*.

**iSCSI and NFS have no service to tick.** They just use the adapter that can reach the storage.

**vMotion across subnets?** Select the *vMotion* TCP/IP stack in step 3. It gets its own gateway. You can't change the stack later, and then the host uses **only** this stack for vMotion.

On a standard switch, with commands:

```bash
esxcli network ip interface add --interface-name=vmk1 --portgroup-name="vMotion"
esxcli network ip interface ipv4 set --interface-name=vmk1 --type=static --ipv4=192.168.10.11 --netmask=255.255.255.0
esxcli network ip interface tag add --interface-name=vmk1 --tagname=VMotion
```

Common tags: `Management`, `VMotion`, `VSAN`, `VSANWitness`, `faultToleranceLogging`, `vSphereReplication`, `NVMeTCP`.

Test it against another host:

```bash
vmkping -I vmk1 192.168.10.12
# An adapter on the vMotion stack
vmkping -S vmotion -I vmk1 192.168.10.12
```

## Add a Port Group with a VLAN

For a standard switch. **Use exactly the same name on every host**, otherwise machines can't move there with vMotion.

```bash
esxcli network vswitch standard portgroup add --vswitch-name=vSwitch0 --portgroup-name="PG-20-APP"
esxcli network vswitch standard portgroup set --portgroup-name="PG-20-APP" --vlan-id=20
esxcli network vswitch standard portgroup list
```

Set the three security options to *Reject*, unless the software in the machine needs them:

```bash
esxcli network vswitch standard portgroup policy security set --portgroup-name="PG-20-APP" \
  --allow-promiscuous=false --allow-mac-change=false --allow-forged-transmits=false
```

The VLAN must also be allowed on the physical switch port.

## Use Large Packets (MTU 9000)

All parts of the path need the same value. If one is smaller, large packets are lost: ping works, but vMotion or storage hangs.

**Change them in this order:**

1. The physical switches, and the storage.
2. The virtual switch.
3. The VMkernel adapter.

```bash
esxcli network vswitch standard set --vswitch-name=vSwitch1 --mtu=9000
esxcli network ip interface set --interface-name=vmk2 --mtu=9000
# The real test: a large packet that must not be split
vmkping -I vmk2 -d -s 8972 192.168.20.12
```

8972 is 9000 minus 28 bytes for the headers. **No answer?** Something on the path is still at 1500.

To go back, use the opposite order.

## Set the Name and DNS

```bash
esxcli system hostname set --fqdn=esxi-01.example.com
esxcli network ip dns server add --server=10.0.0.10
esxcli network ip dns server add --server=10.0.0.11
esxcli network ip dns search add --domain=example.com
esxcli network ip dns server list
```

Then test both directions:

```bash
nslookup esxi-01.example.com
nslookup 10.0.1.20
```

**Is the host already in vCenter?** Then empty it, remove it from vCenter, rename it, and add it again. vCenter makes a new certificate for it ([KB 307780](https://knowledge.broadcom.com/external/article/307780)).

## Change a Firewall Rule

ESXi has ready-made rule sets. Limit them to the addresses that need them.

```bash
esxcli network firewall ruleset list
```

Example: allow SSH only from the admin network. **Add the address first, then close the rest**, so that you don't lock yourself out:

```bash
esxcli network firewall ruleset allowedip add --ruleset-id=sshServer --ip-address=10.0.5.0/24
esxcli network firewall ruleset set --ruleset-id=sshServer --allowed-all=false
esxcli network firewall ruleset allowedip list --ruleset-id=sshServer
```

Back to open for all: `--allowed-all=true`. Some sets belong to the system, and you can't change them.

## Verify

- [ ] `esxcli network ip interface list` shows the adapter with the right MTU
- [ ] `vmkping` to another host answers, with the right packet size
- [ ] The host is connected in vCenter
- [ ] A test machine can move to the host and back

## See also

- [ESXi — Ports](../architecture/ports.md)
- [ESXi — Procedures](procedures.md)
- [Broadcom: create a VMkernel adapter](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-networking/setting-up-vmkernel-networking/create-a-vmkernel-adapter-on-a-host-associated-with-a-vsphere-distributed-switch.html)
