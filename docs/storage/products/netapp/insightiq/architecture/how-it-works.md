---
description: "How Dell InsightIQ 6.4 works: OneFS API collection as the insightiq user, local or NFS datastore, web interface on port 8000, and File System Analytics over NFS."
tags:
  - architecture
  - dell
---
# Dell InsightIQ — How It Works

<div class="kb-summary">
How Dell InsightIQ 6.4 works: it connects to each PowerScale cluster's OneFS API (port 8080 by default) as the insightiq user, stores what it collects in a local or NFS datastore, and serves its web interface on port 8000. File System Analytics also uses NFS to the cluster.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Overview

<!-- b1-iiq -->
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

```mermaid
flowchart LR
    U["Browser"] -->|"HTTPS 8000"| I["InsightIQ<br/>(Simple or Scale)"]
    I -->|"OneFS API, port 8080<br/>by default, user insightiq"| P["PowerScale<br/>clusters"]
    I -->|"File System Analytics<br/>(NFS)"| P
    I --> DS["Datastore<br/>(local or NFS)"]
```

## Collecting From PowerScale

InsightIQ connects to each cluster with the **insightiq** user, which is predefined in OneFS. You set its password on the
cluster. It connects to the OneFS port, 8080 unless you enter another when adding the cluster. Dell recommends adding a
cluster to only one InsightIQ at a time.

## Storing Data

InsightIQ keeps its data in a local datastore or on an NFS export. Dell's space estimates assume six months of history.
See [Capacity](../capacity/index.md).

## File System Analytics

File System Analytics needs the NFS service on the PowerScale cluster, and ports 111, 300, 302, 304 and 2049 open on it.

## Web Interface

Users sign in at `https://<address>:8000/insightiqui/login`. The installation creates the local **administrator** user,
which can't be deleted.

## Supported OneFS Versions

Dell's compatibility table shows InsightIQ 6.4.x supported, with some limitations, on OneFS 9.5 and 9.7 to 9.15, and
not supported on OneFS 9.6. Clusters with FIPS or STIG hardening aren't supported.

---

## See also

- [Insightiq — Design Standards](../design-standards/)
- [Insightiq — Integrations](../integrations/)
- [Insightiq — Deploy](../../deploy/)
