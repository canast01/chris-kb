---
description: "Aria Automation vracli reference: status, log-bundle, disk-mgr, network, proxy, ntp, vrli, remote-syslog, certificate, cluster and deploy.sh, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - operations
  - cli
  - vracli
  - kubectl
  - vmware

---
# Aria Automation — CLI Reference

<div class="kb-summary">
The vracli commands and scripts Broadcom's Aria Automation 8.18 guide documents on the appliance: status, log bundles, disk, network, proxy, NTP, log forwarding, certificates and cluster tasks, plus deploy.sh and kubectl checks.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page listed vracli subcommands that don't exist (for example for cluster health,
restores, databases and support bundles); they've been removed. Use `vracli --help` and `vracli <command> --help` on
your appliance.

```mermaid
flowchart LR
    V["vracli"] --> S["status, log-bundle,<br/>disk-mgr"]
    V --> N["network, proxy,<br/>ntp, vrli"]
    V --> C["certificate,<br/>cluster"]
    D["/opt/scripts/deploy.sh"] --> P["start and stop<br/>services"]
```

## Commands in Broadcom's Guide

| Command | Use |
|---|---|
| `vracli status` | Appliance and cluster status (`vracli status first-boot --wait 600` waits for first boot) |
| `vracli log-bundle` | Log bundle from all reachable nodes (run on one node; `--collector-timeout` defaults to 1000 seconds) |
| `vracli disk-mgr` | Disk use; `vracli disk-mgr resize` after growing disks |
| `vracli network dns set`, `vracli network k8s-subnets` | DNS servers and internal Kubernetes ranges |
| `vracli proxy show`, `vracli proxy set` | Internet proxy |
| `vracli ntp status` | Time settings |
| `vracli vrli set`, `vracli remote-syslog set` | Log forwarding |
| `vracli certificate ingress` | Ingress certificate |
| `vracli cluster join`, `vracli cluster remove` | Cluster membership |
| `vracli ceip on` or `off` | Customer experience program |
| `vracli security fips` | FIPS mode |
| `/opt/scripts/deploy.sh --shutdown`, `/opt/scripts/deploy.sh` | Stop and start services on all nodes |
| `kubectl get pods --all-namespaces` | Pod status |

---

## See also

- [Aria Automation — Operational Procedures](../procedures/)
- [Aria Automation — Scripts Reference](../scripts/)
- [Aria Automation — Health Checks](../health-checks/)
