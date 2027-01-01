---
description: "Aria Automation FAQ: installation, sizing, identity, start and stop, logs and backup, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - faq
  - operations

---
# Aria Automation — FAQ

<div class="kb-summary">
Answers to common VMware Aria Automation questions from Broadcom's 8.18 documentation: installation, sizing, identity, starting and stopping, logs and backup.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Design

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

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

### How is it installed?

With Aria Suite Lifecycle, using the Easy Installer or an existing Lifecycle environment.

### Does it need Workspace ONE Access?

Yes. You import an existing instance or deploy a new one during installation.

### How big is an appliance?

Medium profile 12 vCPU, 54 GB, 246 GB; extra large 24 vCPU, 96 GB, 246 GB.

## Operations

### How do I stop and start it safely?

`/opt/scripts/deploy.sh --shutdown`, power off; power on, `/opt/scripts/deploy.sh`. Start Workspace ONE Access and load
balancers first.

### How do I collect logs for support?

`vracli log-bundle` on one node.

### Is there a vracli backup command?

No. Use Broadcom's Aria Suite backup and restore guides.
