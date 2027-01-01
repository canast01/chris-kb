---
description: "Aria Operations for Logs procedures: restart, power off, add or remove workers, index partitions and archiving, and certificates, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - operations
  - vmware

---
# Aria Operations for Logs — Procedures

<div class="kb-summary">
Procedures for VMware Aria Operations for Logs 8.18 from Broadcom's documentation: restarting the service, powering off a node safely, adding and removing worker nodes, configuring retention and archiving, and installing a custom certificate.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Use the web interface as a Super Admin user. Restarting closes every user session; removing a node loses
its data.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Check health"
n_b: "Change approved"
n_c: "One change"
n_d: "Check health again"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

**Restart the service**

1. **Management > Cluster**, select the node, **Restart**.
2. Afterwards, check syslog from the ESXi hosts is arriving again.

**Power off a node**

Use **Shut Down Guest** in vSphere, or as root over SSH run `shutdown -h now`. Power off before changing virtual
hardware.

**Add a worker node**

Deploy the OVA at the same size and choose **Join Existing Deployment** with the primary node's address. Don't remove
nodes within 30 minutes of adding new ones.

**Remove a failed worker node**

Only remove a node that has failed, and back it up first: removing a node loses its data.

1. **Management > Cluster**, find the worker, click the pause icon and **Continue**. It enters maintenance mode and stops
   receiving logs.
2. Remove it from the cluster as Broadcom's guide describes.

**Retention and archiving**

**Log Management > Index Partitions**: create a partition with a filter and retention period, and turn on archiving to an
NFS v3 or v4 mount if you need longer retention.

**Custom certificate**

**Configuration > SSL**: upload a PEM certificate, as described in "Install a Custom SSL Certificate".

## Verify

- Health checks pass after each change

---

## See also

- [Aria Operations for Logs — Health Checks](../health-checks/)
- [Aria Operations for Logs — Common Issues](../../troubleshooting/common-issues/)
- [Aria Operations for Logs — CLI Reference](../cli-reference/)
