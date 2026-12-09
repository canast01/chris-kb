---
description: "Aria Operations health checks: cluster status, administrative alerts, cloud proxies, log disk space and node status, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Health Checks

<div class="kb-summary">
Health checks for VMware Aria Operations 8.18: cluster status in the admin interface, administrative alerts, cloud proxy status, disk space under /storage/log, and the node status call load balancers use.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. The shell check runs on a cloud proxy over SSH, which is off by default.

```mermaid
flowchart LR
    A["Admin UI:<br/>cluster online"] --> B["Administrative<br/>alerts"] --> C["Cloud proxies<br/>up"] --> D["cprc-cli -s"]
```

## Run This Routine

1. In `https://<primary-node>/admin`, the cluster and every node are online.
2. **Operations > Alerts > Administrative Alerts**: no open alerts about the cluster, such as `/storage/log` running out
   of space.
3. **Administration > Cloud Proxies**: every cloud proxy is up.
4. On a cloud proxy, print its status and connection to the cluster:

```bash
cprc-cli -s
```

```text title="What to look for"
The life-cycle status, configuration, version and the connection to the Aria Operations cluster.
```

5. Load balancers can check `/suite-api/api/deployment/node/status`; healthy nodes return `ONLINE`.

## Verify

- All nodes and cloud proxies online, and no open administrative alerts

---

## See also

- [Aria Operations Common Issues](../../troubleshooting/common-issues/)
- [Aria Operations Procedures](../procedures/)
- [Aria Operations — CLI Reference](../cli-reference/)
