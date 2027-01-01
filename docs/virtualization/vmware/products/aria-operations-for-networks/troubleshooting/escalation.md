---
description: "Aria Operations for Networks 6.14 escalation: what to gather, support bundles and the support tunnel, from Broadcom's documentation."
tags:
  - aria-networks
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Networks — Escalation

<div class="kb-summary">
Escalating Aria Operations for Networks 6.14 problems: gather version, service status and a support bundle, open a Broadcom support case, and enable the support tunnel if support asks to connect.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Earlier versions of this page used a pairing script and service names that aren't documented; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Version, status"
n_b: "Support bundle"
n_c: "Broadcom case"
n_d: "Support tunnel\nif asked"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Gather

- `show-version` and `show-version history`
- `show-service-status` and `disk-usage` from the affected VMs
- A support bundle for the affected platform and collector VMs ([Diagnostics](diagnostics.md))

## Support Tunnel

The support tunnel lets support connect to your platform and collector VMs over a secured connection. Turn it on in
**Settings > Infrastructure and Support > Support** (Support Tunnel toggle), or with `support-tunnel` in the CLI, only
when support asks, and turn it off afterwards.

---

## See also

- [Aria Operations for Networks — Diagnostics](../diagnostics/)
- [Aria Operations for Networks — Common Issues](../common-issues/)
