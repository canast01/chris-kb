---
description: "Aria Automation health checks: vracli status, kubectl get pods, vracli disk-mgr and load balancer health, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - operations
  - vmware

---
# Aria Automation — Health Checks

<div class="kb-summary">
Health checks for VMware Aria Automation 8.18 using commands from Broadcom's guide: vracli status, the pods in all namespaces, disk use by service logs, and the load balancer health monitor on 8008.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Run the commands over SSH as root on any appliance.

```mermaid
flowchart LR
    A["vracli status"] --> B["kubectl get pods<br/>--all-namespaces"] --> C["vracli disk-mgr"] --> D["LB health 8008"]
```

## Run This Routine

1. Check every service pod is Running or Completed; a three-node cluster shows three of each:

```bash
kubectl get pods --all-namespaces
```

```text title="What to look for"
Every pod Running or Completed. Pods stuck in Pending, CrashLoopBackOff or Error need attention.
```

2. `vracli status` shows the appliance and cluster state.
3. `vracli disk-mgr` shows disk use, including space taken by service logs.
4. In the load balancer, every node passes the health monitor on port 8008.

## Verify

- All pods healthy, disks not filling, and every node in the load balancer pool

---

## See also

- [Aria Automation — Common Issues](../../troubleshooting/common-issues/)
- [Aria Automation — Operational Procedures](../procedures/)
- [Aria Automation — CLI Reference](../cli-reference/)
