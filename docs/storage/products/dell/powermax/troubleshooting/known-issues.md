---
tags:
  - troubleshooting
  - powermax
  - dell
  - known-issues
description: "Catalog of known PowerMax bugs, error codes, and workarounds covering Unisphere, SRDF, host connectivity, and Solutions Enabler."
---
# Dell PowerMax — Known Issues and Error Codes

<div class="kb-summary">
Catalog of known PowerMax bugs, error codes, and workarounds covering Unisphere, SRDF, host connectivity, and Solutions Enabler.

*Applies to: PowerMax 2000/8000, Unisphere 10.x, SE 10.x*
</div>

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

![Dell PowerMax — Known Issues and Error Codes](../../../../../assets/storage-dell-powermax-troubleshooting-known-issues.svg)





```d2
direction: down

symptom: Identify Symptom {shape: diamond}
host_connectivity: "Host Connectivity" {shape: rectangle}
srdf: "SRDF" {shape: rectangle}
unisphere: "Unisphere" {shape: rectangle}
solutions_enabler: "Solutions Enabler" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> host_connectivity: investigate
symptom -> srdf: investigate
symptom -> unisphere: investigate
symptom -> solutions_enabler: investigate
host_connectivity -> resolution
srdf -> resolution
unisphere -> resolution
solutions_enabler -> resolution
```

## Before you begin

- PowerMax alerts appear in Unisphere for PowerMax → Alerts Dashboard.
- Use `symcfg list -health` via Solutions Enabler to get array health status.
- ESRS / SRS must be active for Dell proactive support and SRDF remote replication monitoring.

## Host Connectivity

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Host sees LUN but cannot write — `No access` | PowerMax | Masking view not including host initiator | Add host initiator to correct masking view in Unisphere → Host Groups | N/A |
| iSCSI host loses path after PowerMax iSCSI IP change | PowerMax | Host iSCSI discovery DB not updated | Run `iscsiadm -m discovery -t st -p <new-ip>`; reconnect sessions | N/A |

## SRDF

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| SRDF/S pair shows `Not Ready` | PowerMax | There are several possible causes | **Don't resume it just because the link works again.** Check both arrays and protect R2, then follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) | N/A |
| SRDF/A is falling behind | PowerMax | There are several possible causes, including a slow link, more writes, or a cache or DSE problem | Follow the [SRDF/A common issues](../../srdf-a/troubleshooting/common-issues.md#srdfa-is-falling-behind). Dell's SRDF guide doesn't mention an SRDF/A journal | N/A |

## Unisphere

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Unisphere UI shows `Array unavailable` | Unisphere 10.x | SYMAPI server not running on Unisphere host | Restart: `symapid stop; symapid start` | N/A |
| Performance dashboard shows `No data` | Unisphere 10.x | Performance data collection not enabled | Enable: Unisphere → System → Manage → Performance Collection | N/A |

## Solutions Enabler

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `stordaemon` not running — all SE commands fail | SE 10.x | `stordaemon` service crashed | Restart: `stordaemon restart all` | N/A |
| `Error 40: No devices discovered` | SE 10.x | SYMAPI server not connected to PowerMax | Check SYMAPI config: `cat /opt/emc/SYMCLI/bin/symapi/config/options` | N/A |

## See also

- [Dell PowerMax — Common Issues](../common-issues/)
- [Dell SRDF-A — Known Issues](../../srdf-a/troubleshooting/known-issues.md)
- [Dell SRDF-S — Known Issues](../../srdf-s/troubleshooting/known-issues.md)
