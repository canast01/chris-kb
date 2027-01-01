---
description: "Aria Operations for Networks 6.14 health checks: CLI service, disk and connectivity status, collector pairing and the Infrastructure page, from Broadcom's documentation."
tags:
  - aria-networks
  - operations
  - vmware

---
# Aria Operations for Networks — Health Checks

<div class="kb-summary">
Health checks for Aria Operations for Networks 6.14 from Broadcom's guide: show-service-status, disk-usage and show-connectivity-status in the consoleuser CLI on each VM, pair-collector status on collectors, and the Infrastructure page's Overall Health in the UI.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Earlier versions of this page used `systemctl` and Linux service names over SSH as `ubuntu`; the product's
documented interface is the `consoleuser` CLI, used below.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "show-service-status"
n_b: "disk-usage"
n_c: "show-connectivity-status"
n_d: "UI: Overall Health"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Run This Routine

1. SSH to each platform and collector VM as `consoleuser` and run (the `(cli)` prompt is the product's shell):

```bash
show-service-status
disk-usage
show-connectivity-status
show-version
```

```text title="What to look for"
show-service-status lists each service as running (for example "ElasticSearch is running."); anything not running
is a problem. disk-usage shows partition use; act before partitions fill. show-connectivity-status shows the
connection to the platform and support services.
```

2. On each collector: `pair-collector platform-pair-status` shows the pairing with the platform.
3. In the UI, **Settings > Infrastructure and Support > Overview and Updates**: check Overall Health, including
   backup failures, and that every node is online.

## Verify

- All services running, disks healthy, collectors paired, no failed backups

---

## See also

- [vRNI Common Issues](../../troubleshooting/common-issues/)
- [AON Operational Procedures](../procedures/)
- [vRNI CLI Reference](../cli-reference/)
