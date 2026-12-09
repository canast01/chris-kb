---
tags:
  - architecture
  - dell
description: "How It Works reference covering Overview, Architecture, HA and Write Cache Mirroring, Hardware Models, Storage Pool Architecture and 3 more sections."
---
# Unity — How It Works

<div class="kb-summary">
How It Works reference covering Overview, Architecture, HA and Write Cache Mirroring, Hardware Models, Storage Pool Architecture and 3 more sections.

*Applies to: Unity XT*
</div>

!!! warning "Only the Unity commands on this page were checked"
    The `uemcli` commands were checked against Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19,
    September 2026). The rest of this page, including sample output, version numbers and other vendors' steps,
    hasn't been checked yet. Check those details in Dell's documentation for your version.

![Unity — How It Works](../../../../../assets/storage-dell-unity-architecture-how-it-works.svg)

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Host\n(FC / iSCSI / NFS / SMB)" as HOST
participant "Storage Processor A\n(active)" as SPA
participant "Storage Processor B\n(standby / HA)" as SPB
participant "Cache\n(DRAM + SSD)" as CACHE
participant "Drive Enclosures\n(SAS / NL-SAS / NVMe)" as DISK
participant "Unisphere\n(management)" as UI

== 1. Host I/O path ==
HOST -> SPA: Block or file I/O
SPA -> CACHE: Check read cache / stage write
CACHE -> DISK: Destage or read from disk
DISK --> CACHE: Data
CACHE --> SPA: Serve data
SPA --> HOST: Response

== 2. HA sync + admin operations (independent of host I/O) ==
SPA -> SPB: Mirror cache + sync state
UI -> SPA: Provision LUN / NAS server
UI -> SPB: Monitor standby health
@enduml
```

## Overview

Dell Unity XT is a mid-range unified storage platform delivering block (FC, iSCSI) and file (NFS, SMB) from a single system. It uses a dual storage processor (SP A / SP B) active-active architecture with write-cache mirroring. Administration is via Unisphere for Unity (GUI) or `uemcli` (CLI).

## Architecture

```d2
direction: right

SPA: "Storage Processor A\n(active for owned LUNs/NAS" {shape: rectangle}
SPB: "Storage Processor B" {shape: rectangle}
POOL: "Drive Pool\nRAID-5 / RAID-10 / NL-SAS" {shape: rectangle}
NAS: "NFS · SMB · FTP\nData Mover" {shape: rectangle}
SAN: "iSCSI · FC\nBlock LUNs" {shape: rectangle}
NH: "NAS Clients" {shape: rectangle}
SH: "SAN Hosts" {shape: rectangle}

SPA -> SPB
SPB -> POOL
SPA -> NAS
SPA -> SAN
SPB -> NAS
NAS -> SAN
NAS -> NH
SAN -> SH
```

## HA and Write Cache Mirroring

Unity XT uses an active-active dual-SP model:

- LUN and NAS server ownership is distributed across SP A and SP B
- Each resource is owned by exactly one SP at a time; resources can be rebalanced or fail over automatically
- Write cache is **continuously mirrored** between SPs over a dedicated internal interconnect — no acknowledged write is lost on SP failure
- Battery-backed units (BBUs) on each SP protect write cache during power loss
- On SP failure, the surviving SP takes ownership of all resources within ~30 seconds; host multipath drivers (PowerPath, MPIO) redirect automatically

## Hardware Models

| Model | Max Raw Capacity | Notes |
|---|---|---|
| Unity XT 380 | ~2 PB | Entry mid-range; hybrid or all-flash |
| Unity XT 480 | ~4 PB | Mid-range; higher SP performance |
| Unity XT 680 | ~8 PB | High-end mid-range |
| Unity XT 880 | ~12 PB | Maximum scale for mid-range |
| Unity All-Flash (F-series) | Varies | No spinning disk; optimised for low latency |
| UnityVSA | Software-defined | ESXi-hosted; dev/test and small environments only |

## Storage Pool Architecture

![Storage Pool Architecture](../../../../../assets/storage-dell-unity-architecture-how-it-works-mermaid-svg.svg)

| Drive Type | Tier | Use |
|---|---|---|
| NVMe SSD | Tier 0 | Ultra-low latency; FAST VP performance tier |
| SAS SSD | Tier 1 | High IOPS; performance tier in hybrid pools |
| NL-SAS | Tier 3 | High capacity; archive and backup targets |

## Data Services

| Service | Description |
|---|---|
| Inline deduplication + compression | All-flash pools only; reduces effective capacity consumption |
| FAST VP | Automated sub-LUN tiering between drive tiers in a pool |
| FAST Cache | Dedicated SAS Flash drives as read/write cache for hybrid pools |
| Snapshots | Space-efficient redirect-on-write at LUN and filesystem level |
| Thin provisioning | Pool space consumed only as data is written |
| Consistency groups | Group LUNs for crash-consistent snapshots |
| Replication | Async or sync to a remote Unity or PowerStore |

## Networking

| Network | Protocol | Interface |
|---|---|---|
| Host block (FC) | Fibre Channel | 8/16/32 Gb FC HBAs |
| Host block (iSCSI) | iSCSI | 10/25 GbE Ethernet |
| Host file (NAS) | NFS / SMB | 10/25 GbE Ethernet |
| Management | HTTPS / SSH | Dedicated 1 GbE port per SP |

## Key CLI Commands

These only show information (Dell's *Unity Unisphere CLI User Guide* 5.5.5). Replace `<switches>` with your approved
connection options, **including `-d <array>`**; see [CLI Reference](../operations/cli-reference.md#connect-safely).

```text
uemcli <switches> /sys/general show -detail        # system health state
uemcli <switches> /stor/config/pool show -detail   # pool space, FAST Cache, health
uemcli <switches> /event/alert/hist show           # active alerts
uemcli <switches> /prot/rep/session show           # replication session state
uemcli <switches> /sys/soft/ver show               # installed OE version
uemcli <switches> /prot/snap show                  # snapshots
```

Every object has a **Health state**; anything other than **OK (5)** needs a look. See
[Health Checks](../operations/health-checks.md) for what each value means.

---

## See also

- [Unity — Design Standards](../design-standards/)
- [Unity — Integrations](../integrations/)
- [Unity — Deploy](../../deploy/)
