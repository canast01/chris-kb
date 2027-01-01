---
description: "Aria Operations for Logs known limits: no WAN clustering, Small size for tests only, AD child domains, node removal and FIPS, from Broadcom's 8.18 documentation."
tags:
  - troubleshooting
  - aria-operations-for-logs
  - vmware
  - known-issues

---
# Aria Operations for Logs — Known Issues

<div class="kb-summary">
Known limits of VMware Aria Operations for Logs 8.18 stated in Broadcom's documentation, and where to find each release's known issues.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. The issues earlier versions of this page listed couldn't be traced to Broadcom's documents and have been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "Limit"
n_g: "8.18 guide"
n_i: "Release issues"
n_r: "Release notes"
n_l -> n_g
n_i -> n_r
```

| Limit | Details |
|---|---|
| WAN or geo-clustering | Not supported; all nodes on one Layer 2 network |
| Small size | For tests and proofs of concept only |
| AD child domains | Not supported with Active Directory sign-in; use Workspace ONE Access |
| Removing a worker node | Loses its data; back it up first, and wait 30 minutes after adding nodes |
| FIPS mode | Can't be turned off once on |
| Syslog aggregation | Adds connections, not events per second; this product can't act as an aggregator |

## Release Issues

Each maintenance release's notes, in Broadcom's [8.18 documentation](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf),
list its known issues.

---

## See also

- [VMware Aria Operations for Logs — Common Issues](../common-issues/)
- [VMware Aria Operations — Known Issues](../../aria-operations/troubleshooting/known-issues.md)
