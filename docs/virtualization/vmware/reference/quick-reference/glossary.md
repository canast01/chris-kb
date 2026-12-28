---
tags:
  - reference
  - vmware
description: "Short, plain meanings of the VMware words you see most."
---
# Virtualization Glossary

<div class="kb-summary">
The VMware words that you see most, in plain English.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

vc: "vCenter"
cl: "Cluster"
h: "ESXi hosts"
vm: "VMs"
ds: "Datastore"
pg: "Port group"

vc -> cl: manages
cl -> h
h -> vm: runs
vm -> ds: files
vm -> pg: network
```

## Computing

| Word | Meaning |
|---|---|
| **ESXi** | The software on a server that runs VMs. Now also called ESX |
| **vCenter** | The server that manages all hosts and VMs. VMs keep running without it |
| **Cluster** | A group of hosts that share their resources |
| **HA** | Starts VMs again on another host after a host fails. **The VMs do restart**, so there's a short outage |
| **DRS** | Moves VMs between hosts to share the load |
| **Admission control** | HA rule that keeps room free for a host failure. Counts reservations, not real use |
| **vMotion** | Moves a running VM to another host |
| **EVC** | Makes different processor generations look the same, so that vMotion works |
| **Maintenance mode** | The host is emptied, so that you can work on it |
| **CPU ready** | Time that a VM waited for a processor |
| **Ballooning** | ESXi takes unused memory back from a guest |
| **Swapping** | ESXi puts VM memory on disk. Very slow |
| **PSOD** | Purple screen: ESXi has crashed |

## Storage

| Word | Meaning |
|---|---|
| **Datastore** | The place where VM files are kept |
| **Storage vMotion** | Moves the files of a running VM to another datastore |
| **Snapshot** | Saves the state of a VM for a short time. **It isn't a backup** |
| **Consolidation** | Merges leftover snapshot files into the main disk |
| **Thin disk** | Only uses the space that is written. Can grow until the datastore is full |
| **Latency** | How long one read or write takes |
| **APD / PDL** | The host lost all paths to a device / the device is gone for good |
| **vSAN** | Makes one datastore from the disks inside the hosts |
| **FTT** | Failures to tolerate: how many failures the data survives |
| **Resync** | vSAN copies data again after a failure or change |
| **Storage policy** | Rules for a VM's disks, such as how many copies |

## Network

| Word | Meaning |
|---|---|
| **Port group** | A network that VMs connect to |
| **VDS** | Distributed switch: one switch for many hosts |
| **VMkernel port** | The host's own address, for management, vMotion or storage |
| **MTU** | The largest packet. Must be the same on the whole path |
| **NSX segment** | A virtual network in NSX |
| **TEP** | The address that NSX uses for its tunnels |
| **DFW** | The NSX firewall that sits at each VM |

## Management

| Word | Meaning |
|---|---|
| **SSO / STS** | vCenter's sign-in service, and the part that issues the sign-in tokens |
| **VAMI** | vCenter's own management page, on port 5480 |
| **Lifecycle Manager** | Updates hosts from vCenter |
| **Lockdown mode** | Hosts can only be managed through vCenter |

## See also

- [Quick reference](index.md)
