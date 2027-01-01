---
description: "Dell InsightIQ performance: how InsightIQ collects PowerScale performance data, and the resources it needs, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — Performance

<div class="kb-summary">
Dell InsightIQ collects PowerScale performance data through the OneFS API. Using its performance views is documented in Dell's InsightIQ Administration Guide; this page covers what the installation guide says about collection and resources.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Overview

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_p: "PowerScale"
n_i: "InsightIQ"
n_v: "Performance views\n(Admin Guide)"
n_p -> n_i: "OneFS API"
n_i -> n_v
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

InsightIQ collects performance data from each cluster through the OneFS API (port 8080 by default), as the insightiq
user. DNS is used to resolve IP addresses in performance graphs and breakouts.

Using the performance views is described in Dell's **InsightIQ Administration Guide**, which we haven't reviewed.

## Keeping InsightIQ Itself Fast

- Size the VM or server for your node count: see [Design Standards](../architecture/design-standards.md).
- With an NFS datastore, Dell recommends 10 Gb NICs on the NFS server and InsightIQ.
- Earlier versions of this page gave tuning and baseline numbers we couldn't check; they've been removed.
