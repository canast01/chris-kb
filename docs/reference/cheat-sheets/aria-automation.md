---
tags:
  - reference
  - vmware
  - aria
description: "vracli commands for status, logs, disk, network and certificates on the Aria Automation appliance."
---
# Aria Automation Cheat Sheet

<div class="kb-summary">
Commands on the Aria Automation appliance, from Broadcom's 8.18 guide. Sign in over SSH as root.

*Applies to: VMware Aria Automation 8.18*
</div>

## Look

| Command | What it shows |
|---|---|
| `vracli status` | State of the appliance and the cluster |
| `kubectl get pods --all-namespaces` | State of the services. Most run in the namespace `prelude` |
| `vracli disk-mgr` | Disk space |
| `vracli ntp status` | Time settings |
| `vracli proxy show` | Internet proxy |

## Change something

| Command | What it does |
|---|---|
| `vracli log-bundle` | Makes a log bundle of all nodes. Run it on one node |
| `vracli disk-mgr resize` | Uses the new space after you made a disk bigger |
| `vracli network dns set` | Changes the DNS servers |
| `vracli proxy set` | Changes the proxy |
| `vracli certificate ingress` | Works with the web certificate |
| `/opt/scripts/deploy.sh --shutdown` | **Stops the services on all nodes** |
| `/opt/scripts/deploy.sh` | Starts the services on all nodes |

Add `--help` to a command to see its options on your version.

!!! note "Deployments and catalog items"
    You can't manage these with `vracli`. Use Service Broker or the API.

## See also

- [Command reference](../../virtualization/vmware/products/aria-automation/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/aria-automation/operations/procedures.md)
- [Health checks](../../virtualization/vmware/products/aria-automation/operations/health-checks.md)
