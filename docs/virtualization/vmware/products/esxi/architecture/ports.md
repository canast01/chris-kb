---
tags:
  - esxi
  - networking
  - firewall
  - ports
search:
  boost: 1.5
description: "Firewall ports for ESXi hosts: vCenter, consoles, backup, vMotion, HA, Fault Tolerance, vSAN, storage and NSX, with the heartbeat port that is often forgotten."
---
# ESXi — Ports and Network Requirements

<div class="kb-summary">
The ports that an ESXi host needs, sorted by what they are for.

*Applies to: ESX 9.x · ESXi 8.0 and 7.0*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "vCenter"
e: "ESXi host"
o: "Other hosts"
s: "Storage"
v -> e: "TCP 443, 902"
e -> v: "UDP 902\nheartbeat"
e -> o: "vMotion,\nHA, vSAN"
e -> s: "iSCSI,\nNFS, NVMe"
```
!!! warning "Often forgotten: UDP 902 from the host to vCenter"
    The host sends a sign of life every 10 seconds. If vCenter gets none for 60 seconds, it shows the host as **disconnected**, although the VMs still run ([Broadcom](https://knowledge.broadcom.com/external/article/323612/esxi-host-disconnects-from-vcenter-serve.html)).

## Before you begin

- These are the ports of the firewall **between** networks. The host also has its own firewall: `esxcli network firewall ruleset list`
- Keep vMotion, vSAN and storage in their own networks. Then most of these rules aren't needed at all
- The full list, for each version: [ports.broadcom.com](https://ports.broadcom.com/home/vSphere)

## vCenter and Hosts

| Port | Direction | What for |
|---|---|---|
| TCP 443 | vCenter → host | management |
| TCP 902 | vCenter → host | management, console in the browser |
| **UDP 902** | **host → vCenter** | sign of life |
| TCP 80, 9000, 9084 | between both | updates with Lifecycle Manager |
| TCP 9080 | between both | I/O filters |

Don't switch off port 80 on the host. It only sends you on to 443, and [Broadcom says to keep it](https://knowledge.broadcom.com/external/article/415427/is-http-port-80-required-for-vsphere-esx.html).

## People and Tools

| Port | Direction | What for |
|---|---|---|
| TCP 443 | admin → host | Host Client, Remote Console 11 and later |
| TCP 902 | admin → host | console in the Host Client |
| TCP 902 | backup proxy → host | backup over the network |
| TCP 22 | jump server → host | SSH. Normally off |
| UDP 161 | monitoring → host | SNMP questions |
| UDP 162 | host → monitoring | SNMP alarms |

The browser console goes **through vCenter**. So normal users don't need a way to the hosts.

Port 903 is only for versions before 6.5. CIM (5988, 5989) and SLP (427) are old, and Broadcom is removing them. Open them only if a hardware tool still needs them.

## Services the Host Needs

| Port | What for |
|---|---|
| UDP and TCP 53 | DNS |
| UDP 123 | time |
| UDP or TCP 514, TCP 1514 | logs. 1514 is with encryption |

## Between Hosts

| Port | What for |
|---|---|
| TCP 8000 | vMotion |
| TCP 902 | copy a VM that is switched off |
| TCP and UDP 8182 | vSphere HA. **Both directions** |
| TCP and UDP 8100, 8200, 8300 | Fault Tolerance |
| UDP 6081 | NSX overlay, also to the Edge nodes |

If HA can't use 8182, hosts can't see each other, although everything else works.

**vSAN:**

| Port | What for |
|---|---|
| TCP 2233 | the data |
| UDP 12321 | members of the cluster |
| UDP 12345, 23451 | the same, older. Broadcom's pages disagree if they are still needed, so open them |
| TCP 8080 | storage policies |

Witness and stretched clusters: [vSAN ports](../../vsan/architecture/ports.md). NSX Manager: [NSX ports](../../nsx/architecture/ports.md).

## Storage

| Port | What for |
|---|---|
| TCP 3260 | iSCSI |
| TCP 2049 | NFS 3 and 4.1 |
| TCP and UDP 111, and the mount ports of your array | only NFS 3 |
| TCP 4420, 8009 | NVMe over TCP. 8009 is for discovery |

## vSphere Replication

| Port | Direction |
|---|---|
| TCP 31031 | source host → replication server, old way |
| TCP 32032 | the same, with encryption |
| TCP 31031 and 32032 | source hosts → hosts at the target, *Enhanced* |

To go back with Site Recovery, *Enhanced* needs both ports in **both directions**. See [vSphere Replication ports](../../vsphere-replication/architecture/ports.md#replication-traffic).

## Verify

From another computer:

```bash
nc -zv <host> 443
nc -zv <host> 902
```

On the host:

```bash
esxcli network firewall get
esxcli network firewall ruleset list
nc -z <iscsi-address> 3260
vmkping -I <vmotion-vmk> <other-host-vmotion-address>
```

`nc` **can't prove a UDP port**: no answer looks the same as success. For UDP 902, look in vCenter if the host stays connected. A test of **TCP** 902 from host to vCenter fails, and that is normal.

## Sources

- Broadcom: [ESXi 7 and 8 ports](https://knowledge.broadcom.com/external/article?legacyId=2039095), [VM console through a firewall](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-vsphere-networking/securing-the-network-with-firewalls/connecting-to-the-virtual-machine-console-through-a-firewall.html)

## See also

- [vCenter ports](../../vcenter/architecture/ports.md)
- [vSAN ports](../../vsan/architecture/ports.md)
- [NSX ports](../../nsx/architecture/ports.md)
