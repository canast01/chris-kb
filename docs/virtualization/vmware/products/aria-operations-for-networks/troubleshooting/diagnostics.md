---
description: "Aria Operations for Networks 6.14 diagnostics: CLI status commands and support bundles, from Broadcom's documentation."
tags:
  - aria-networks
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Networks — Diagnostics

<div class="kb-summary">
Collecting diagnostics for Aria Operations for Networks 6.14 from Broadcom's guide: CLI status commands on each VM, and support bundles from Settings > Infrastructure and Support > Support or the support-bundle CLI command.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Earlier versions of this page used tcpdump, journalctl and Linux service commands as `ubuntu`; they've
been replaced with the documented tools.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "CLI status"
n_b: "Support bundle\n(UI or CLI)"
n_c: "Download"
n_a -> n_b
n_b -> n_c
```

## CLI Checks

| Command | Shows |
|---|---|
| `show-service-status` | Services running or not |
| `disk-usage` | Partition usage |
| `show-connectivity-status` | Connectivity to the platform and support services |
| `pair-collector platform-pair-status` | Collector pairing |
| `ping`, `nslookup`, `telnet` | Reachability of data sources |

## Support Bundles

1. **Settings > Infrastructure and Support > Support**.
2. Select the platform and collector VMs (or all), **Create Support Bundle**, **Yes**.
3. Download it when it's ready. On a medium system it can take over fifteen minutes. Only two bundles are kept.

From the CLI: `support-bundle create`, `support-bundle list`, `support-bundle delete --bundle <name>`.

---

## See also

- [vRNI Common Issues](../common-issues/)
- [vRNI Escalation](../escalation/)
