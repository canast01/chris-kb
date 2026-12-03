---
tags:
  - architecture
  - dell
description: "How It Works reference covering Overview, Host-Side MPIO Stack, Path States, Load-Balancing Policies, Failover and Recovery and 2 more sections."
---
# PowerPath — How It Works

<div class="kb-summary">
How It Works reference covering Overview, Host-Side MPIO Stack, Path States, Load-Balancing Policies, Failover and Recovery and 2 more sections.

*Applies to: PowerPath*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    This page still needs a full review. Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

![PowerPath — How It Works](../../../../../assets/storage-dell-powerpath-architecture-how-it-works.svg)

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Application" as APP
participant "PowerPath\n(multipath driver)" as PP
participant "Path A\n(HBA-0 → Fabric A → SP-A)" as PA
participant "Path B\n(HBA-0 → Fabric A → SP-B)" as PB
participant "Path C\n(HBA-1 → Fabric B → SP-A)" as PC
participant "Path D\n(HBA-1 → Fabric B → SP-B)" as PD
participant "Storage Array" as ARR

APP -> PP: I/O request
PP -> PP: Select optimal path\n(Adaptive / CLARiion CLB)
PP -> PA: Send I/O (active path)
PA -> ARR: FC frame
ARR --> PA: Response
PA --> PP: I/O complete

note over PP,PD: On path failure —\nauto failover to next\nactive path in <1s
@enduml
```

## Overview

Dell PowerPath is a host-side multipath I/O driver that sits between the OS block device layer and the physical HBA/iSCSI initiator layer. It intercepts I/O destined for storage LUNs and distributes it across all available physical paths, providing automatic failover on path loss and load balancing across healthy paths. PowerPath presents a single virtual (pseudo) device per LUN to the OS regardless of how many physical paths exist.

## Host-Side MPIO Stack

```d2
direction: right

HOST: "Host — Linux / Windows / VMware" {shape: rectangle}
PP: "PowerPath\n(MPIO driver" {shape: rectangle}
P1: "HBA0 → Fabric A → SP-A" {shape: rectangle}
P2: "HBA0 → Fabric A → SP-B" {shape: rectangle}
P3: "HBA1 → Fabric B → SP-A" {shape: rectangle}
P4: "HBA1 → Fabric B → SP-B" {shape: rectangle}
ARRAY: "Storage Array\nPowerMax / Unity" {shape: rectangle}

HOST -> PP
PP -> P1
PP -> P2
PP -> P3
PP -> P4
P1 -> P2
P2 -> P3
P3 -> P4
P4 -> ARRAY
```

## Path States

On startup, PowerPath discovers all LUNs visible across all HBA ports and groups paths to the same LUN into a single pseudo device.

| State | Meaning |
|---|---|
| `alive` | Path is healthy and eligible for I/O |
| `dead` | Path has failed I/O tests; excluded from routing |
| `unlic` | Path is not licensed; I/O will not be sent over this path |

## Load-Balancing Policies

| Policy | Code | Description |
|---|---|---|
| CLAROpt | `co` | CLARiiON optimization: default for Unity, VNX and CLARiiON (not available for other classes) |
| RoundRobin | `rr` | Even distribution across all paths regardless of ALUA state (not recommended for Dell arrays) |
| BasicFailover | `bf` | Uses one path; fails over to another on failure; no load balancing |

Keep the array class's default policy: co for Unity, VNX and CLARiiON; so for Symmetrix; ad (adaptive) for PowerMax, PowerStore and VPLEX (Dell PowerPath 8.x CLI reference). co is available only for Unity, VNX and CLARiiON.

## Failover and Recovery

On path failure, PowerPath automatically marks the path `dead` and re-routes I/O to remaining `alive` paths within milliseconds. Path restoration is automatic — when a failed path recovers, `powermt restore` (run periodically by the daemon or manually) retests dead paths and promotes them back to `alive`.

## Supported Platforms

| OS | Notes |
|---|---|
| Linux (RHEL, SLES, Ubuntu) | RPM/DEB package; integrates with dm-multipath (replaces it) |
| Windows Server | MSI installer; presents pseudo devices as disk objects |
| VMware ESXi | vSphere plug-in; used with PowerMax and Unity |
| AIX, HP-UX, Solaris | Legacy OS support — check PowerPath compatibility matrix |

## Key Commands

```bash
powermt display              # show all pseudo devices and path states
powermt display dev=all      # verbose path detail per device
powermt restore              # retest dead paths and restore alive
powermt check_registration   # verify PowerPath license is registered
```


```text title="Expected output"
Symmetrix ID: 000123456789ABCD
Logical Device ID: 0001
state=alive; policy=SymmOpt; queued-IOs=0; total-IOs=12847392
------------ Host --------- -- Logical Device -- -- Dev -- -- Symmetrix -- -- Logical
Initiator    Name          Sym ID             Attr Sts Logical  ID          Device
c0t0d0       emc0          000123456789ABCD   N   U   0001      000123456789ABCD 0001
c1t1d0       emc0          000123456789ABCD   N   U   0001      000123456789ABCD 0001
c2t2d0       emc0          000123456789ABCD   N   D   0001      000123456789ABCD 0001
c3t3d0       emc0          000123456789ABCD   N   U   0001      000123456789ABCD 0001

Restore: 1 dead path(s) restored, 0 path(s) still dead
Registration: PowerPath license registered for Symmetrix ID 000123456789ABCD
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt: command not found` | Install EMC PowerPath software or add /opt/PowerPath/bin to your PATH environment variable. |
    | `Restore: 0 dead path(s) restored, 0 path(s) still dead` | All paths are already alive; this is normal output if no paths were previously marked dead. |
---

## See also

- [Powerpath — Design Standards](../design-standards/)
- [Powerpath — Integrations](../integrations/)
