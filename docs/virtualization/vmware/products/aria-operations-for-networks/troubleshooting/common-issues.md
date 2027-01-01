---
description: "Aria Operations for Networks 6.14 common issues: data source errors, services, lockouts and pairing, from Broadcom's documentation."
tags:
  - aria-networks
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Networks — Common Issues

<div class="kb-summary">
Common Aria Operations for Networks 6.14 problems and first checks from Broadcom's guide: data sources not reachable on port 22 or 443, invalid credentials or type mismatch, missing IPFIX privileges, stopped services, and accounts locked after failed logins.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_c: "First check"
n_f: "Fix"
n_s -> n_c
n_c -> n_f
```

| Symptom | First check |
|---|---|
| "Data Source is not reachable from collector VM" or "Error connecting to data source" | Collector can reach the source on port 22 or 443 (`ping`, `telnet` in the CLI); firewall not blocking |
| "Invalid credentials" | Correct the data source credentials |
| "Data source type or version mismatch" | The address is the selected type, and the version is supported |
| "Insufficient privileges to enable IPFix" | Give the vCenter or NSX account the privileges the guide lists |
| "Invalid Response from Data Source" | Often clears next polling cycle; contact support if it persists |
| Services not running | `show-service-status`; `services restart <service>` |
| Collector not sending data | `pair-collector platform-pair-status` on the collector |
| UI login locked | Five failed logins lock the account for 15 minutes, adding 15 minutes per later failure, up to one day |

---

## See also

- [AON Diagnostics](../diagnostics/)
- [AON Escalation](../escalation/)
- [AON Health Checks](../../operations/health-checks/)
