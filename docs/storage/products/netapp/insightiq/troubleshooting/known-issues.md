---
description: "Dell InsightIQ 6.4 known limitations from Dell's installation guide: FIPS and STIG clusters, OneFS 9.6, FSA query timeouts and DR failover of an NFS datastore."
tags:
  - troubleshooting
  - insightiq
  - dell
  - known-issues

---
# Dell InsightIQ — Known Issues

<div class="kb-summary">
Known limitations of Dell InsightIQ 6.4 stated in Dell's installation guide, and where to find the full list of known issues in Dell's release notes.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Before you begin

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "Limitation"
n_g: "Installation guide"
n_i: "Other issues"
n_r: "Release notes / KB"
n_l -> n_g
n_i -> n_r
```
The known issues and error codes earlier on this page couldn't be traced to Dell's documents, so they've been removed.
The limits below come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide**.

## Limitations From the Guide

| Limitation | Details |
|---|---|
| FIPS or STIG-hardened clusters | Not supported; InsightIQ won't work with them |
| OneFS 9.6 | Not supported with InsightIQ 6.4.x |
| File System Analytics on large file systems | A few complex queries can time out, leaving blanks in reports. No workaround |
| NFS datastore on a PowerScale cluster that fails over | InsightIQ can't keep running; the export path and IP can't be changed after deployment |
| Ubuntu for InsightIQ Scale | Online installation only; no offline (dark site) install |

## Where to Find Known Issues

- The **release notes** for your InsightIQ version on Dell Support.
- Dell's knowledge base, searching for the exact error.

---

## See also

- [Dell PowerScale — Known Issues](../../../dell/powerscale/troubleshooting/known-issues.md)
- [NetApp ONTAP — Known Issues](../../ontap/troubleshooting/known-issues.md)
