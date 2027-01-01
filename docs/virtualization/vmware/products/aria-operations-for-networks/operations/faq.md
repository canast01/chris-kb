---
description: "Aria Operations for Networks 6.14 FAQ: CLI login, backups, support bundles, sizing and naming, from Broadcom's documentation."
tags:
  - aria-ops-networks
  - faq
  - operations

---
# Aria Operations for Networks — FAQ

<div class="kb-summary">
Answers to common Aria Operations for Networks 6.14 questions from Broadcom's guide: the CLI user, what backups cover, support bundles, sizing and the VCF 9 name.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## General

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_g: "Broadcom guide"
n_q -> n_f
n_f -> n_g
```

### Which user runs CLI commands?

`consoleuser`, over SSH or the VM console.

### What is it called in VCF 9?

VCF Operations for networks.

### Which TLS versions are supported?

TLS 1.2 and 1.3.

## Operations

### What do backups include?

Configuration only, not flows or application data. Restore needs the same version on a fresh deployment.

### How many support bundles are kept?

Two at a time; creating a third deletes the oldest.

### Do I need a new licence to upgrade?

Only for a major version upgrade.
