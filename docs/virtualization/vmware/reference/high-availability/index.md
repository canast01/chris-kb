---
tags:
  - reference
description: "High availability step by step: how much downtime is allowed, what can fail together, and which VMware feature helps with what."
---
# High Availability Design

<div class="kb-summary">
What can fail, what takes over, and how long it takes.

*Applies to: vSphere 8.0 U3 · vSphere 9.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Power A"
q: "Power B"
1: "Rack 1:\nswitch, hosts"
2: "Rack 2:\nswitch, hosts"
c: "One cluster:\nmachines restart in\nthe other rack"
p -> 1
q -> 2
1 -> c
2 -> c
```

## 1. How Much Downtime Is Allowed?

Ask the owner of the service, not the technicians.

| Promise | Downtime in a year |
|---|---|
| 99.5% | 44 hours |
| 99.9% | 9 hours |
| 99.99% | 53 minutes |
| 99.999% | 5 minutes |

**Each extra 9 costs much more.** Most services are fine with 99.9%.

## 2. What Can Fail Together?

Go through the list. For each one ask: *if this is gone, what else is gone?*

- [ ] A disk, a network card, a power supply
- [ ] A host
- [ ] A switch
- [ ] A rack, or its power
- [ ] The storage
- [ ] The whole site
- [ ] DNS, time and sign-in. **They're often forgotten, and everything needs them**

## 3. What Takes Over?

| Feature | Helps when | Interruption | Data lost |
|---|---|---|---|
| Two network cards, two paths | a cable, card or switch fails | seconds or less | none |
| vSphere HA | a host fails | minutes: the machine **restarts** | what wasn't saved yet |
| vSphere FT | a host fails | hardly any | none |
| Database cluster | a server or its database fails | seconds to a minute | none, if synchronous |
| Stretched vSAN | a site fails | minutes: machines restart | none on disk |
| Replication with SRM | a site fails | minutes to hours | seconds to minutes |
| Backup | data is damaged | hours to days | since the last backup |

**None of these helps against a deleted file or an attack, except the backup.**

## vSphere HA: Settings That Count

- **Admission control: on.** It keeps enough room for the machines of a failed host
- **Order of restart:** DNS and sign-in first, then databases, then applications
- **Two machines that replace each other** must not run on the same host. Make a DRS rule: *Separate Virtual Machines*
- **Two datastores** for the heartbeat, if you use shared storage
- **Test it once:** switch off a host in a quiet hour

??? info "Fault Tolerance (FT)"

    A second copy of the machine runs on another host all the time.

    - **Up to 2 vCPUs** with vSphere Standard, **up to 8** with Enterprise Plus or VVF
    - At most 4 such machines on a host, by default
    - Needs its own fast network, 10 Gbit/s
    - **Not** for machines on NSX networks, and not for NSX Managers or Edges
    - The copy makes the same mistakes: if Windows crashes, both crash

    Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/providing-fault-tolerance-for-virtual-machines/fault-tolerance-requirements-limits-and-licensing.html).
??? info "Stretched vSAN: two sites, one cluster"

    | Connection | Waiting time, both ways | Speed |
    |---|---|---|
    | Between the two sites | 5 ms at most | 10 Gbit/s at least |
    | To the witness, up to 10 hosts per site | 200 ms at most | 2 Mbit/s for 1,000 components |
    | To the witness, 11 hosts or more | 100 ms at most | the same |

    **The witness belongs in a third place.** If it's in one of the two sites, and that site fails, everything stops. For its size, see [Broadcom's table](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/vsan-deployment-administration-and-monitoring/vsan-planning-and-deployment/working-with-virtual-san-stretched-cluster/deploying-a-witness-appliance.html).

## Network

- Every host has **two cards, to two switches**
- **You don't need LACP for this.** The Distributed Switch moves the traffic over by itself
- Never mix: *Route based on physical NIC load* is for ports **without** LACP. An older version of this page put them together
- **vSAN:** one active card and one standby ([Broadcom](https://blogs.vmware.com/cloud-foundation/2025/05/27/vsan-networking-teaming-for-performance))
- Keep management, vMotion and storage in separate VLANs

## Load Balancers and Databases

- Use **two** load balancers. Let them check the **application**, not only the port. A server can answer and still show errors
- **SQL Server:** Always On. **Oracle:** RAC or Data Guard. **PostgreSQL:** for example Patroni. **MySQL:** InnoDB Cluster
- A cluster needs a **majority**, so use three votes. With two, nobody knows who's right

## 4. Test It

A second path that was never tested often doesn't work.

- [ ] Pull one cable, and switch off one switch
- [ ] Switch off one host
- [ ] Move a database to the other server and back
- [ ] Write down how long it took, and who was missing
- [ ] Repeat it **every year**, and after large changes

Get approval first, and choose a quiet hour.

## See also

- [VMware Platform Design Decisions](../design-decisions/index.md)
- [vSAN — Design Standards](../../products/vsan/architecture/design-standards.md)
- [Capacity Planning](../../../../reference/capacity-planning/index.md)
