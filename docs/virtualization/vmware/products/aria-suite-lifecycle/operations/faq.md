---
description: "Aria Suite Lifecycle FAQ: managed products, sizing, VMware Identity Manager support, upgrades, patches and logs, from Broadcom's 8.18 documentation."
tags:
  - aria-suite-lifecycle
  - faq
  - operations

---
# Aria Suite Lifecycle — FAQ

<div class="kb-summary">
Answers to common VMware Aria Suite Lifecycle questions from Broadcom's 8.18 documentation: what it manages, sizing, identity, upgrades and logs.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## General

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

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

vRealize Suite Lifecycle Manager. From VCF 9.0 the function is part of VCF Operations.

### What does it manage?

Aria Automation, Automation Config, Automation Orchestrator, Aria Operations, Operations for Logs, Operations for
Networks and VMware Identity Manager 3.3.

### How big is the appliance?

2 vCPU, 6 GB memory and 78 GB thick-provisioned disk.

## Maintenance

### Does it support Workspace ONE Access 20.x?

No. It uses VMware Identity Manager 3.3.

### Is vracli available on Lifecycle?

No. `vracli` is the Aria Automation appliance's tool.

### Where are the logs?

`/var/log/vrlcm/vrlcm-server.log` (engine) and `/var/log/vrlcm/vrlcm-xserver.log` (service layer).
