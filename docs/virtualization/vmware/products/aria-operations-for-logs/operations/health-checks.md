---
description: "Aria Operations for Logs health checks: Management > Cluster, System Monitor, inactive hosts and storage free space, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - operations
  - vmware

---
# Aria Operations for Logs — Health Checks

<div class="kb-summary">
Health checks for VMware Aria Operations for Logs 8.18: cluster node status, the System Monitor's resource, query and statistics views, inactive hosts, and free space on the storage partition.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Use the web interface as a Super Admin user. The shell check needs SSH as root (port 22).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Management > Cluster"
n_b: "System Monitor"
n_c: "Inactive hosts"
n_d: "Storage free space"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Run This Routine

1. **Management > Cluster**: every node is connected; none is in maintenance mode unless planned.
2. **Management > System Monitor**: for each node (**Show resources for**), check **Resources** (CPU, memory, IOPS,
   storage), **Active Queries** and **Statistics**. The left charts cover the last five minutes; the right ones the last
   24 hours.
3. **Management > Hosts**: no host you expect has stopped sending.
4. On each node, check the storage partition:

```bash
df -h /storage/var
```

```text title="What to look for"
The Use% of /storage/var. When free space drops below 3%, Aria Operations for Logs retires the oldest data,
so a full partition means data is being lost early, not that the appliance has stopped.
```

## Verify

- All nodes connected, resources inside normal ranges, and hosts reporting

---

## See also

- [Aria Operations for Logs — Common Issues](../../troubleshooting/common-issues/)
- [Aria Ops for Logs — Procedures](../procedures/)
- [Aria Operations for Logs — CLI Reference](../cli-reference/)
