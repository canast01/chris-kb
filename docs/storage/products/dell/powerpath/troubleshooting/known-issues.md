---
tags:
  - troubleshooting
  - powerpath
  - dell
  - known-issues
description: "Catalog of known PowerPath bugs, error codes, and workarounds covering path management, installation, and PPMA."
---
# Dell PowerPath — Known Issues and Error Codes

<div class="kb-summary">
Catalog of known PowerPath bugs, error codes, and workarounds covering path management, installation, and PPMA.

*Applies to: PowerPath/VE, PowerPath for Linux/Windows 6.x*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    This page still needs a full review. Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

![Dell PowerPath — Known Issues and Error Codes](../../../../../assets/storage-dell-powerpath-troubleshooting-known-issues.svg)





```d2
direction: down

symptom: Identify Symptom {shape: diamond}
path_management: "Path Management" {shape: rectangle}
installation_and_licensing: "Installation and Licensing" {shape: rectangle}
ppma_powerpath_management_appliance: "PPMA (PowerPath Management Appliance)" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> path_management: investigate
symptom -> installation_and_licensing: investigate
symptom -> ppma_powerpath_management_appliance: investigate
path_management -> resolution
installation_and_licensing -> resolution
ppma_powerpath_management_appliance -> resolution
```

## Before you begin

- PowerPath is a kernel-level multipath driver — issues often appear as host I/O errors, not PowerPath messages.
- Linux: `powermt display dev=all` shows path state; `powermt check_registration` verifies license.
- Windows: `powermt display dev=all` from PowerPath Management Console or CLI.

## Path Management

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Device shows `dead` path(s) | PowerPath 6.x | FC port or iSCSI session failure | Check HBA/NIC connectivity; rescan: `powermt restore` | N/A |
| All paths `dead` — device inaccessible | PowerPath 6.x | SAN fabric or storage array issue; or PowerPath license expired | Verify SAN health; check license: `powermt check_registration` | N/A |
| PowerPath not claiming new LUN | PowerPath 6.x | PowerPath auto-claim disabled or device blocked | Run `powermt config` to claim new devices | N/A |

## Installation and Licensing

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `powermt: command not found` after install | Linux | PATH not updated for PowerPath binaries | Add `/sbin` or `/usr/sbin` to PATH; or run `powermt` with full path | N/A |
| `License expired` — paths still active | PowerPath 6.x | Evaluation/trial license expired; permanent license not applied | Add the permanent license key with `emcpreg -add <key>` (or `emcpreg -install`), then check it with `powermt check_registration` | N/A |
| PowerPath upgrade fails with `driver conflict` | Linux | Old PowerPath kernel module not removed | Run `rpm -qa | grep EMCpower.LINUX`, then `rpm -ev` with that package name; reboot; reinstall new version | N/A |

## PPMA (PowerPath Management Appliance)

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| PPMA not discovering hosts | PPMA | Agents on hosts not pointing to PPMA IP | Update PowerPath agent config on hosts to point to new PPMA IP | N/A |

## See also

- [Dell PowerPath — Common Issues](../common-issues/)
- [Dell PowerStore — Known Issues](../../powerstore/troubleshooting/known-issues.md)
- [Dell PowerMax — Known Issues](../../powermax/troubleshooting/known-issues.md)
