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

!!! danger "`powermt restore` is a change, not a check"
    It tests paths and **changes their state**. If a working path fails its test, PowerPath **marks it dead**, and may mark other paths on the same adapter and port dead too. It also tries to bring back dead storage devices. If they died because of write errors, more writes could make the damage worse. It **doesn't bring back saved settings**.

    **Never run it automatically at startup.** Find and fix the cause first. Then use it only in an approved change, with Dell's guide for your version.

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

note over PP,PD: On path failure —\nPowerPath uses the\npaths that still work
@enduml
```

## Overview

Dell PowerPath is a host-side multipath I/O driver that sits between the OS block device layer and the physical HBA/iSCSI initiator layer. It intercepts I/O destined for storage LUNs and distributes it across all available physical paths, providing automatic failover on path loss and load balancing across healthy paths. PowerPath presents a single virtual (pseudo) device per LUN to the OS regardless of how many physical paths exist.

## Host-Side MPIO Stack

```d2
direction: down
h: "Host: the app sees ONE disk"
p: "PowerPath: picks a path"
p1: "HBA 0, fabric A, SP-A"
p2: "HBA 0, fabric A, SP-B"
p3: "HBA 1, fabric B, SP-A"
p4: "HBA 1, fabric B, SP-B"
a: "Storage array" {shape: cylinder}
h -> p
p -> p1 -> a
p -> p2 -> a
p -> p3 -> a
p -> p4 -> a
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

When a path fails, PowerPath marks it `dead` and sends the data over the paths that still work. It tests dead paths from time to time, so a repaired path often comes back by itself.

## Supported Platforms

| OS | Notes |
|---|---|
| Linux (RHEL, SLES, Ubuntu) | RPM/DEB package; integrates with dm-multipath (replaces it) |
| Windows Server | MSI installer; presents pseudo devices as disk objects |
| VMware ESXi | vSphere plug-in; used with PowerMax and Unity |
| AIX, HP-UX, Solaris | Legacy OS support — check PowerPath compatibility matrix |

## Key Commands

These commands only read:

```bash
powermt display              # one line for each adapter, with its dead paths
powermt display dev=all      # every device and every path
powermt check_registration   # is the license valid?
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

---

## See also

- [Powerpath — Design Standards](design-standards.md)
- [Powerpath — Integrations](integrations.md)
