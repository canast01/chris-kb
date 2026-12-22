---
tags:
  - nutanix
  - troubleshooting
  - alerts
description: "Common Nutanix alerts and NCC results, what they mean, what to do first, and the Nutanix KB article for each one."
---
# Nutanix — Alerts and KB Articles

<div class="kb-summary">
Common alerts and check results, with the article that Nutanix keeps up to date. Use it to find the right article quickly.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## Before you begin

Always read the linked article before you act, because the steps can change per version. Some need a sign-in to the Nutanix portal.

```d2
direction: right

al: "Alert or\nNCC result"
kb: "Find the KB\nnumber in it"
ch: "Check your\nversion"
fx: "Follow the\nsteps"
cs: "Not solved?\nOpen a case"

al -> kb -> ch -> fx -> cs
```

---

## Nodes and services

| Alert or symptom | What it means | First step | Article |
|---|---|---|---|
| **Node Marked To Be Detached From Metadata Ring** (A1054) | A CVM or its metadata service was down for 30 minutes, crashed several times, or its metadata disk failed | Find out why it was down. Don't touch another node | [KB for A1054](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA00e000000CsclCAC) |
| **CVM Service(s) Restarting Frequently** (A1032) | A service keeps crashing | Collect logs and open a case | [KB-2472](https://portal.nutanix.com/kb/2472) |
| **Stargate Temporarily Down** | The storage service on a node is down for more than 5 minutes. Critical after 4 hours | Check for disk problems on that node | [KB for this alert](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA032000000TVMhCAO) |
| **Node Failure** (A1137) | A host stopped answering, and its VMs were started elsewhere | Check power and network | [KB-10612](https://portal.nutanix.com/kb/10612) |
| **check_ntp** fails | Time servers are missing, can't be reached, or the time differs | Check the servers and UDP 123. **Never set the time back by hand on a CVM** | [KB-4519](https://portal.nutanix.com/kb/4519) |

---

## Storage

| Alert or symptom | What it means | First step | Article |
|---|---|---|---|
| Fault tolerance **0** for `EXTENT_GROUPS` | Some data has too few copies right now | Wait for the rebuild. No maintenance | [KB-2584](https://portal.nutanix.com/kb/2584) |
| **Not enough free space to tolerate a node failure** (A101047) | Too full to rebuild after losing a node | Free or add space | [KB for A101047](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA0600000008gVyCAI) |
| Container nearly full | The container reached its own limit, or the pool is full | Check the advertised capacity | [KB-2476](https://portal.nutanix.com/kb/2476) |
| Cluster out of space | VMs stop or become read-only | Priority 1 case | [KB-2018](https://portal.nutanix.com/kb/2018) |
| Space doesn't come back after deleting | Recycle Bin and background cleaning | Wait, or empty the Recycle Bin | [KB about freeing space](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA03200000098CQCAY) |
| Disk offline or failed | A disk has errors. After three times in an hour, the cluster removes it | Check the disk, cable and controller | [KB-1113](https://portal.nutanix.com/kb/1113) |
| **System Non-Root Partitions Space Usage High** (A1031) | The CVM's own disk is filling up | Delete old bundles, only as described | [KB-1540](https://portal.nutanix.com/kb/1540) |

---

## VMs and network

| Alert or symptom | What it means | First step | Article |
|---|---|---|---|
| **NoHostResources** when a VM starts | Affinity to a host that isn't available, or a host in maintenance | Check the VM's affinity | [KB-8673](https://portal.nutanix.com/kb/8673) |
| A VM restored with Veeam doesn't start | It kept the affinity to hosts of the old cluster, which Prism doesn't show | `acli vm.affinity_unset <vm>` | [KB-17487](https://portal.nutanix.com/kb/17487) |
| VMs in one VLAN can't reach the gateway | The VLAN is the switch's native VLAN | Set VLAN `0` on the Nutanix network | [KB about native VLAN](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA032000000TVwUCAW) |

---

## Replication

| Alert or symptom | What it means | First step | Article |
|---|---|---|---|
| **Remote Replication is Lagging** (A110260) | Copies arrive later than planned | Check bandwidth | [KB for A110260](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA00e000000bsd0CAA) |
| **Skipped Replication Of Snapshot** (A1113) | A newer snapshot was ready before the older one was copied | Check bandwidth and schedule | [KB for A1113](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA032000000TWIuCAO) |
| Replication hangs | Not all CVMs can reach each other | Open TCP 2009 and 2020 between **all** CVMs | [KB about ports](https://portal.nutanix.com/page/documents/kbs/details?targetId=kA0320000000515CAA) |

---

## Problems in a certain release

For bugs in your exact version, use the sources that Nutanix updates:

- The **release notes** of your version, with known and solved problems.
- **Field advisories and security advisories** on the portal. Subscribe to them by mail.
- NCC: a newer NCC version knows newer problems. Update it often.

---

## See also

- [Nutanix — Common Issues](../common-issues/)
- [Nutanix — Escalation](../escalation/)
