---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Common Dell VPLEX problems (lost host access, suspended I/O, rebuilds, Metro link outages, director faults, back-end paths) with read-only first checks from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Common Issues

<div class="kb-summary">
Common Dell VPLEX problems and where to start for each, using read-only commands from Dell's GeoSynchrony 6.2 SP2 CLI guide. Fixes that change the configuration belong in an approved change, and Metro link-outage recovery follows the documented choose-winner and resume-at-loser steps.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Common Issues](../../../../../assets/storage-dell-vplex-troubleshooting-common-issues.svg)

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. The checks below only show information; for the full sequence see
[Diagnostics](diagnostics.md).

!!! danger "Don't guess in a Metro"
    During a link outage, choosing the wrong winning cluster discards the writes made at the other cluster. Use the
    documented steps in [Procedures](../operations/procedures.md#metro-inter-cluster-link-outage), and open a Dell
    case if you aren't sure.

## Incident Triage

```text
VPlexcli:/> health-check
VPlexcli:/> cluster status
VPlexcli:/> consistency-group summary
VPlexcli:/> rebuild status
```

## Issue Reference

| Symptom | Likely areas | First checks |
|---|---|---|
| A host loses access to all its VPLEX volumes | Host zoning or HBA, the storage view, front-end ports | `export initiator-port show-logins *`, `export storage-view summary`, `export port summary` |
| A host loses one volume | The volume was removed from the view, or a back-end path or array problem | `export storage-view checkconfig`, `virtual-volume summary`, `connectivity validate-be -d` |
| I/O suspended on a consistency group (Metro) | Inter-cluster link outage and the detach rules | `cluster status` (look for cluster departure), `consistency-group summary`, `connectivity validate-wan-com` |
| Group shows requires-resume-at-loser | The link healed; the losing cluster waits for you | Stop applications at the losing cluster, then follow [Procedures](../operations/procedures.md#metro-inter-cluster-link-outage) |
| Distributed device rebuilding | Normal after a link outage or a leg coming back | `rebuild status`; watch progress until complete |
| Cluster health minor failure | Often unreachable storage volumes | `connectivity validate-be -d`, `storage-volume summary` |
| Director missing or restarted | Hardware or software fault | `ll /engines/*/directors`, `director uptime`; open a Dell case |
| Cluster Witness not reachable (Metro) | Network to the Witness server | `ll /cluster-witness`, `health-check --cluster_witness` |
| `health-check --full` reports warnings | Configuration not optimal (for example a single-port view) | Read each warning; `export storage-view checkconfig` |

## What Not to Do

| Don't | Why |
|---|---|
| Choose both clusters as the winner | Both clusters write independently; one side's changes are lost later |
| Run resume-at-loser with applications still running at the losing cluster | Applications see data change under them |
| Destroy, unclaim or detach objects to "reset" them | Data loss |
| Restart directors one after another without Dell | Hosts can lose all paths |

## Verify resolution

- `health-check` shows no errors and `cluster status` shows **ok**
- `consistency-group summary` shows no suspended groups
- `rebuild status` shows nothing unexpected
- Every affected host has all its paths back

---

## See also

- [Vplex — Diagnostics](../diagnostics/)
- [Vplex — Escalation](../escalation/)
- [Vplex — Health Checks](../../operations/health-checks/)
