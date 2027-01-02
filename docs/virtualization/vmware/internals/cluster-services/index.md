---
tags:
  - internals
  - vmware
search:
  boost: 1.5
description: "vSphere HA, DRS, Fault Tolerance and vCLS: what each one does, what happens when a host fails, and the settings to choose."
---
# vSphere Cluster Services

<div class="kb-summary">
HA restarts machines, DRS balances them, and FT runs a second copy. What each one can do, and what to set.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
h: "A host fails"
ft: "Machine with FT:\nthe copy takes over,\nno outage"
ha: "All others:\nHA restarts them,\na few minutes"
dr: "DRS balances\nthe hosts again"
h -> ft
h -> ha
ft -> dr
ha -> dr
```

## Who Does What?

| What happens | HA | DRS | FT |
|---|---|---|---|
| A host fails | Restarts the machines | | The copy takes over at once |
| One host is too full | | Moves machines | |
| The guest crashes | Restarts it, with *VM Monitoring* | | **Doesn't help.** The copy crashes too |
| Hardware gets weak | | Empties the host, with *Proactive HA* | |
| **vCenter is down** | Still works | Stops | Still works |

**In short:** turn on HA and DRS in every cluster. Use FT only for a few small machines that may never stop.

## HA: Restart After a Failure

Hosts contact each other every second. After about **15 seconds** without an answer, a host counts as failed. Then the machines must start, so plan for a few minutes.

HA also looks at two shared datastores. So it can tell a dead host from one that only lost its network:

| No network, and | Then the host is |
|---|---|
| no sign on the datastores | **Failed.** HA restarts its machines |
| still a sign on the datastores | **Isolated**, or the cluster is split. The machines still run |

Source: [Failure detection](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/how-vsphere-ha-works/host-failure-types-and-detection.html).

### What to Set

| Setting | Choose |
|---|---|
| **Admission control** | *Cluster resource percentage*, for 1 failed host. It keeps room free, and stops you from starting too much |
| **Restart priority** | Highest for domain controllers, DNS and databases. Then High, Medium, Low, Lowest. *Disabled* means: never restart |
| **Isolation response** | Default: leave the machines on. With vSAN: *Power off and restart* |
| **VM Component Protection** | On, if the storage is on a network. It helps when a host loses its storage |
| **VM Monitoring** | On for machines that often hang. It needs VMware Tools |

??? info "Slots, the old way to count"

    *Slot policy* divides the cluster into equal pieces. One piece fits the **largest** reservation: CPU (at least 32 MHz), and memory with overhead. One machine with a large reservation makes all slots large, so few machines can start. `das.slotCpuInMHz` and `das.slotMemInMB` set an upper limit.

    *Dedicated failover hosts* stay empty until something fails.

## DRS Balances the Load

Since vSphere 7, it checks every minute how well each machine runs. That's the **DRS score**, where 100% is best.

| Automation | At the start | Later |
|---|---|---|
| Manual | You decide | You decide |
| Partially automated | DRS | You decide |
| **Fully automated** | DRS | DRS. **Best for most** |

How often it moves machines: [levels 1 to 5](../vsphere-resource-management/index.md#drs-levels). Level 3 is fine.

### Rules

| Rule | Use it for |
|---|---|
| **Separate** machines | Two domain controllers, or two nodes of a cluster |
| **Keep together** | Machines that talk a lot |
| **Should** run on these hosts | Almost always the better one. HA may ignore it |
| **Must** run on these hosts | Only for licenses. HA obeys it too. **If none of these hosts is left, the machine stays off** |

**Proactive HA** empties a host when the server reports weak hardware, such as a dead power supply. It needs a plug-in from the server maker.

## Fault Tolerance

A second copy runs on another host, and gets every change many times a second. If the first host fails, the copy goes on without a break.

**It doesn't protect against errors inside:** a bad update or a deleted file is in both copies. You still need backups.

| Limit | Value |
|---|---|
| Virtual CPUs | 8 with Enterprise Plus, 2 with Standard |
| Memory | 128 GB, all reserved |
| On each host | 4 machines and 8 CPUs, by default |
| Network | Its own, with 10 Gbit/s |
| Doesn't work with | Snapshots, Storage vMotion, physical RDM, vSphere Replication |

Backup software still works, because its snapshots hold only the disks. Source: [How FT works](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/providing-fault-tolerance-for-virtual-machines/how-fault-tolerance-works.html).

**For databases,** the cluster of the application (WSFC, Oracle RAC) is often better. It also helps when the software fails.

## vCLS: the Small Helper Machines

vCenter adds them to each cluster: up to 3, or 2 since 8.0 U3. **In vSphere 7 and 8, DRS needs them.** You can't delete them for good, because vCenter makes new ones.

- **Wrong datastore?** Cluster → **Configure → vSphere Cluster Services → Datastores**
- **Must they go for a while?** Use [retreat mode](../vsphere-monitoring/index.md#the-small-vcls-machines). DRS stops during that time, and HA still works
- **vSphere 9:** DRS and HA don't need them any more ([KB 316514](https://knowledge.broadcom.com/external/article/316514))

## For the Exam

| Question | Answer |
|---|---|
| Where do you turn on HA, DRS and FT? | HA and DRS for the cluster, FT for each machine |
| What sets the slot size? | The **largest** reservation |
| *Partially automated*? | DRS places machines at the start only |
| *Must* rule, no host left | The machine stays off, also with HA |
| Default isolation response | Machines stay on |
| Retreat mode | DRS stops. HA works, without the best placement |
| Snapshot of an FT machine | Turn FT off first |

## See also

- [HA in Depth](../ha-deep-dive/index.md)
- [vSphere Resource Management](../vsphere-resource-management/index.md)
- [vSphere Monitoring](../vsphere-monitoring/index.md)
