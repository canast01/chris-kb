---
description: "Dell InsightIQ reports and File System Analytics: cluster requirements for FSA and known limits, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — Reports

<div class="kb-summary">
Dell InsightIQ reports and File System Analytics (FSA): what the 6.4.0 installation guide requires on the PowerScale cluster for FSA, the known FSA query timeout, and where reports are documented.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## File System Analytics Requirements

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_c: "Cluster: NFS on,\nports open"
n_f: "File System\nAnalytics"
n_r: "Reports"
n_c -> n_f
n_f -> n_r
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

On each PowerScale cluster used with File System Analytics:

- Turn on the NFS service.
- Open ports 111, 300, 302, 304 and 2049.

Dell notes that a few complex FSA queries can time out on large file systems, leaving blanks in reports, with no
workaround.

## Reports

Creating, scheduling and exporting reports is described in Dell's **InsightIQ Administration Guide**, which we haven't
reviewed. During an upgrade, the status of historical report data migration shows on the InsightIQ dashboard.
