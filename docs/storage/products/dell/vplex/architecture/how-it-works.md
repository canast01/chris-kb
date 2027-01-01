---
tags:
  - architecture
  - dell
description: "How Dell VPLEX works: Local and Metro, the storage object hierarchy, write-through cache, detach rules and Cluster Witness, and the WAN limit, from Dell's GeoSynchrony 6.2 SP2 release notes and CLI guide."
---
# VPLEX — How It Works

<div class="kb-summary">
How Dell VPLEX works: it virtualises LUNs from back-end arrays and presents them to hosts as virtual volumes, within one site (VPLEX Local) or across two clusters at synchronous distance (VPLEX Metro), with an optional Cluster Witness. Facts come from Dell's GeoSynchrony 6.2 SP2 release notes and CLI guide.

*Applies to: VPLEX*
</div>

## Overview

From Dell's **GeoSynchrony 6.2 SP2 P1 release notes** (July 2026): VPLEX federates data on different storage arrays.
**VPLEX Local** gives simpler management and non-disruptive data mobility across arrays. **VPLEX Metro** gives data
access and mobility between **two VPLEX clusters within synchronous distances**, using distributed cache coherency.
Other facts on this page come from the **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April
2026).

## Deployment Models

| Model | What it is | Notes from Dell's documents |
|---|---|---|
| VPLEX Local | One cluster at one site | Virtualises and moves data between arrays without disrupting hosts |
| VPLEX Metro | Two clusters, synchronous distance | The guide's configuration limits give a maximum WAN round-trip time of 5 ms; Cluster Witness is optional |

## Storage Object Hierarchy

How the objects build on each other (from Dell's CLI guide):

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Back-end LUN"
n_b: "Storage volume"
n_c: "Extent"
n_d: "Local device"
n_e: "Distributed device"
n_f: "Virtual volume"
n_g: "Host"
n_a -> n_b: "claim"
n_b -> n_c: "extent create"
n_c -> n_d: "local-device create"
n_d -> n_e: "ds dd create (Metro)"
n_d -> n_f: "virtual-volume create"
n_e -> n_f: "virtual-volume create"
n_f -> n_g: "storage view"
```

| Object | Context in the CLI |
|---|---|
| Storage volume | `/clusters/<cluster>/storage-elements/storage-volumes` |
| Extent | `/clusters/<cluster>/storage-elements/extents` |
| Local device (`raid-0`, `raid-1` or `raid-c`) | `/clusters/<cluster>/devices` |
| Distributed device (one leg at each cluster) | `/distributed-storage/distributed-devices` |
| Virtual volume | `/clusters/<cluster>/virtual-volumes` |
| Storage view | `/clusters/<cluster>/exports/storage-views` |

The configuration (metadata) is kept on a **meta-volume**; distributed devices also use **logging volumes**. Both are
under `/clusters/<cluster>/system-volumes`.

## Hardware

A cluster has one or more **engines**; each engine has **directors** (`/engines/<engine>/directors`). Dell's
documents describe two hardware generations, **VS2** and **VS6**. On VS2 the CLI runs on the management server; on
VS6 it runs on MMCS-A. Check Dell's hardware documents for port counts and speeds.

## Cache

Dell's guide lists the virtual volume cache mode as **synchronous (write-through)**: a write is acknowledged after the
back-end storage (and, for a distributed device, both legs) has it.

## Link Failures, Detach Rules and Cluster Witness (Metro)

When the clusters lose contact, each **consistency group's detach rule** decides where I/O continues:

- **winner** rule: I/O continues at the chosen cluster and is suspended at the other
- **no-automatic-winner**: I/O stops at both clusters until someone chooses a winner (`consistency-group choose-winner`)

**Cluster Witness** is optional. According to the guide, it monitors both clusters and lets VPLEX tell an
inter-cluster link failure from a cluster failure, so the right detach rules apply. If the winning cluster has
failed, Witness overrides the rule. It must be in a third failure domain, connected over a VPN to both management
servers. When the link heals, the losing cluster waits for `consistency-group resume-at-loser`. See
[Procedures](../operations/procedures.md#metro-inter-cluster-link-outage).

## Connectivity

| Path | Notes |
|---|---|
| Hosts to VPLEX | Host HBAs to VPLEX front-end ports, through storage views |
| VPLEX to arrays | VPLEX back-end ports to array ports; each storage volume should have 2 or more paths from every director |
| Between clusters (Metro) | WAN COM over Fibre Channel or IP (`health-check` shows the type); `connectivity validate-wan-com` checks it |
| Management | SSH for the CLI, HTTPS for Unisphere; an IPsec VPN between the management servers |

## Key CLI Commands

```text
VPlexcli:/> health-check
VPlexcli:/> cluster status
VPlexcli:/> ll /clusters/cluster-1/virtual-volumes
VPlexcli:/> ds summary
VPlexcli:/> consistency-group summary
VPlexcli:/> ll /cluster-witness
```

See [CLI Reference](../operations/cli-reference.md).

---

## See also

- [Vplex — Design Standards](../design-standards/)
- [Vplex — Integrations](../integrations/)
- [Vplex — Deploy](../../deploy/)
