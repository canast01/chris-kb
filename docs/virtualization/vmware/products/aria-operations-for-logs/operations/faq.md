---
description: "Aria Operations for Logs FAQ: sizing, cluster limits, ports, disk space behaviour, upgrades and password resets, from Broadcom's 8.18 documentation."
tags:
  - aria-ops-logs
  - faq
  - operations

---
# Aria Operations for Logs — FAQ

<div class="kb-summary">
Answers to common VMware Aria Operations for Logs questions from Broadcom's 8.18 documentation: sizing, clusters, ports, disk space, upgrades and passwords.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## General

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_g: "Broadcom 8.18 guide"
n_q -> n_f
n_f -> n_g
```

### What was it called before?

vRealize Log Insight. From VCF 9.0 it's part of VCF Operations.

### How big should the appliance be?

Small (4 vCPU, 8 GB) handles 30 GB a day and is for tests only. Medium (8 vCPU, 16 GB) handles 75 GB, Large (16 vCPU,
32 GB) 225 GB.

### How many nodes can a cluster have?

3 to 18, all on one Layer 2 network.

## Operations

### What happens when the disk fills?

When free space drops below 3%, the oldest data buckets are retired. Archive to NFS to keep data longer.

### Can I skip versions when upgrading?

No. Upgrades are incremental.

### How do I reset the admin password?

As root over SSH, run `li-reset-admin-passwd.sh`, only when no admin can sign in. For the root password, see Broadcom
KB 53649.
