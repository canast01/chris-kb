---
tags:
  - troubleshooting
  - brocade
  - san
  - known-issues
description: "Where to find confirmed Fabric OS defects for your version, and how to read zone merge and port messages safely."
---
# Brocade Fabric OS — Known Issues and Error Codes

<div class="kb-summary">
Where to find confirmed faults for your version, and how to read common messages safely.

*Applies to: Brocade Fabric OS 9.x*
</div>

```d2
direction: down
v: "Find your version"
r: "Read its release notes"
q: "Is your problem listed?" {shape: diamond}
fix: "Plan the version that fixes it"
c: "Collect support files, open a case"
v -> r -> q
q -> fix: "Yes"
q -> c: "No"
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Command names and options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

!!! note "No defect list here"
    The old page listed general faults as if they were known defects. They weren't linked to a Broadcom defect number, so they were removed. **The release notes for your version are the real list.**

## Before you begin

Run `firmwareshow` on each switch, and write down the full version, including the letter at the end.

## Where to Look

- **Release notes** for your version and for every later one. They list open and fixed defects
- [Brocade software support list](https://docs.broadcom.com/doc/Brocade-SW-Support-RM), which shows the versions that are still supported
- **Your switch vendor**, who may support different versions from Broadcom

## Common Messages

| Message | What it means | Next step |
|---|---|---|
| **Zone conflict** on a link | The two sides' zoning can't be merged | [The Fabric Has Split](common-issues.md#the-fabric-has-split) |
| **`ZONE-1071`** | The zoning is too big for the fabric | Remove unused zones through a change |
| **`MAPS-1022`** | A port was marked as a slow device | [A Slow Device Is Holding Up Others](common-issues.md#a-slow-device-is-holding-up-others) |
| **`No device found`** from `nodefind` | That device isn't logged in | [A Host Can't See Its Storage](common-issues.md#a-host-cant-see-its-storage) |

To look up any other code, search Broadcom's [Fabric OS message reference](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/fc-networking/fabric-os-messages/fos-92x-messageref.pdf).

## See also

- [Fabric OS — Common Issues](common-issues.md)
- [SANnav — Known Issues](../../sannav/troubleshooting/known-issues.md)
