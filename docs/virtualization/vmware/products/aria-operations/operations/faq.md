---
description: "Aria Operations FAQ: sizing, HA, continuous availability, cloud proxies, upgrades, backup and CLI tools, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - faq
  - operations

---
# Aria Operations — FAQ

<div class="kb-summary">
Answers to common VMware Aria Operations questions from Broadcom's 8.18 documentation: sizing, HA and continuous availability, cloud proxies, upgrades, backup and command-line tools.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Design

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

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

### How do I size a cluster?

With Broadcom's Sizing Guidelines, KB 2093783.

### Is HA or continuous availability disaster recovery?

No. Both protect within a site. Site Recovery Manager is the only supported DR tool.

### Can I still deploy remote collectors?

No. New remote collectors haven't been supported since 8.10; use cloud proxies.

## Operations

### Will an upgrade keep my edits to default dashboards and alerts?

No. Changes to out-of-the-box content are overwritten. Clone content before editing it.

### Is there a built-in backup?

No. Back up all node VMs with your backup tool, following Broadcom's best practices.

### Which command-line tools does it have?

Its tools are `ops-cli` on analytics nodes and `cprc-cli` on cloud proxies.
