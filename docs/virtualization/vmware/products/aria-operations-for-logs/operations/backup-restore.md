---
description: "Aria Operations for Logs backup and restore: VM-level backups of all nodes, memory impact, restore order (primary, workers, forwarders, agents) and IP rules, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - operations
  - vmware
---
# Aria Operations for Logs — Backup and Restore

<div class="kb-summary">
Backing up and restoring VMware Aria Operations for Logs with VM-level backup or replication, following Broadcom's 8.18 guidance: back up all nodes together, off-peak, and restore the primary node first.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Aria Operations for Logs has no built-in backup. Use your VM backup or replication tool, and check its own
documentation.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Back up all nodes\nat the same time"
n_b: "Restore primary\nfirst"
n_c: "Then workers"
n_d: "Then forwarders\nand agents"
n_e: "Verify"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Back Up

1. Back up or replicate every node of the cluster, and any forwarders, at the same time.
2. Schedule backups off-peak. Broadcom notes memory and swap can reach almost 100% during backups, and workers can
   briefly disconnect; add memory if needed.
3. Before backing up, check there are no configuration problems and the cluster isn't at capacity.
4. Back up agent configuration files on Windows and Linux machines too.

## Restore

1. Power off the nodes being restored, and make sure no one is using a half-working cluster at the original site.
2. Restore the primary node first, then the workers in any order, then forwarders, then agents.
3. If you reuse IP addresses, each node must get back its own original IP and FQDN. Avoid split-brain when the
   original and recovery sites use the same addresses.

## Verify

- Every node is connected in **Management > Cluster**, and new events arrive

---

## See also

- [Aria Ops for Logs — Procedures](../procedures/)
- [Aria Operations for Logs — Common Issues](../../troubleshooting/common-issues/)
- [Aria Operations for Logs — Health Checks](../health-checks/)
