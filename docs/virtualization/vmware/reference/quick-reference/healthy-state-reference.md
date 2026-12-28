---
tags:
  - reference
  - vmware
description: "What good looks like for clusters, storage, network, VMs and management, and where to check it."
---
# Healthy State

<div class="kb-summary">
What good looks like, and where to see it. If something differs, follow the link.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

a: "Look at\na number"
b: "Same as on\na good day?" {shape: diamond}
c: "Healthy"
d: "Follow the link\nin the table"

a -> b
b -> c: yes
b -> d: no
```

| Area | Healthy means | Check it here |
|---|---|---|
| **Hosts** | All **Connected**, none in maintenance mode without a reason | vCenter inventory |
| **Cluster** | HA and DRS on, admission control on | Cluster → **Configure** |
| **Room** | Everything still fits with one host missing | [Capacity planning](../../topics/scenarios/capacity-planning.md) |
| **Builds** | The same ESXi build on every host in a cluster | Cluster → **Updates** |
| **Datastores** | All there on every host, with free space | [Datastore full](../../topics/scenarios/datastore-full-capacity-alarm.md) |
| **Paths** | No dead paths | [Storage paths](../../operations/runbooks/storage-path-validation.md) |
| **vSAN** | Skyline Health is good, nothing resyncs without a reason | Cluster → **Monitor → vSAN** |
| **Disk delay** | Close to your own normal value | [Storage latency](decision-tree-storage-latency.md) |
| **Network** | All uplinks up, no dropped packets | [Network validation](../../operations/runbooks/network-validation.md) |
| **CPU ready** | Below 5% for each virtual processor ([KB 304594](https://knowledge.broadcom.com/external/article/304594)) | [VM slow](decision-tree-vm-slow.md) |
| **Memory** | No swapping | [CPU and memory](../../topics/scenarios/vm-cpu-memory-contention.md) |
| **Snapshots** | None older than 72 hours ([KB 318825](https://knowledge.broadcom.com/external/article/318825)) | [Snapshots](snapshot-quick-reference.md) |
| **Tools** | VMware Tools runs in each VM | VM → **Summary** |
| **vCenter** | Login works, all health lights on port 5480 are green | [vCenter commands](vcenter-commands.md) |
| **Backups** | The last backup worked, and a restore was tested | [Backup failure](../../operations/runbooks/backup-failure.md) |
| **Certificates** | None ends within 6 months | [Certificates](certificate-quick-reference.md) |
| **Time** | The same on all hosts and vCenter | [Time problems](../../topics/scenarios/ntp-drift-sso-certificate.md) |

**Your own normal values are better than any table.** Write them down in the [environment baseline](environment-baseline.md).
