---
tags:
  - troubleshooting
  - vplex
  - dell
  - known-issues
description: "Dell VPLEX known issues from the GeoSynchrony 6.2 SP2 P1 release notes: NDU, Cluster Witness, WAN over FCIP, stuck I/O, events, CLI and UI issues, with Dell's workarounds."
---
# Dell VPLEX — Known Issues and Error Codes

<div class="kb-summary">
Selected known issues from Dell's VPLEX GeoSynchrony 6.2 Service Pack 2 Patch 1 release notes (6.2.2.1.0.40, July 2026), grouped by area, with Dell's workarounds. Check the release notes for your version for the full, current list.

*Applies to: VPLEX GeoSynchrony 6.x*
</div>

![Dell VPLEX — Known Issues and Error Codes](../../../../../assets/storage-dell-vplex-troubleshooting-known-issues.svg)

## Before you begin

Every row comes from the **Known Issues** table in Dell's **VPLEX GeoSynchrony 6.2 SP2 Patch 1 Release Notes**
(Rev. A00, July 2026). It's a selection, shortened; read the release notes for the full text and for your own version.
Command names follow Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide**. For first checks on a live
problem, see [Common Issues](common-issues.md).

## Upgrades (NDU)

| Issue | Problem | Dell's workaround |
|---|---|---|
| VPLEX-66178 | NDU from 6.2.1 or 6.2.1.1 to 6.2.2 with Cluster Witness (SLES 15 P3) fails during the CWS upgrade | Unconfigure Cluster Witness before upgrading systems on 6.2.1 P1 or lower to 6.2.2 |
| VPLEX-21615 | After NDU, call-homes arrive with NOSERIALNUM instead of the system's TLA | Follow KBA 000166580 before the NDU, and check the TLA is still there afterwards |
| VPLEX-3714 | On VS6, QLogic HBAs mishandle BUSY responses, and Linux hosts see I/O stop (intermittent data unavailability) | Upgrade the QLogic driver (qla2xxx-8.07.00.50.06.0-k8) or use Emulex HBAs; see KBA 000169928 |
| VPLEX-55493 | NDU doesn't check whether you're "upgrading" to the same version | None |

## Cluster Witness

| Issue | Problem | Dell's workaround |
|---|---|---|
| VPLEX-15263 | Witness admin state doesn't recover after the Witness VM is paused and resumed on Hyper-V | Restart the NTP service on the Witness VM, then check the connection |

## WAN and Back End

| Issue | Problem | Dell's workaround |
|---|---|---|
| VPLEX-9508 | With FCIP gateways between Metro clusters, high write latency on distributed devices under high write bandwidth | Update the FCIP gateway switches to Brocade FOS 8.2.1 or newer; see KBA 000170150 |
| VPLEX-9928 | I/O to a storage volume that goes offline can get stuck, or crash director firmware | Engage Dell's VPLEX remote support |
| VPLEX-17720 | Rarely, stuck I/O on a virtual volume from a cache-coherency disagreement between directors | None; engage VPLEX remote support |
| VPLEX-37467 | High latency on back-end paths to a RecoverPoint cluster can cause performance problems | Disable the slow path at the switch or RP port; see the release notes for the threshold change |

## Events and Alerts

| Issue | Problem | Dell's workaround |
|---|---|---|
| VPLEX-59518 | A full `/var/log` stopped call-home alerts and blocked UI login | Free space on `/var/log` |

## CLI and UI

| Issue | Problem | Dell's workaround |
|---|---|---|
| VPLEX-44864 | Custom port names can display wrongly in storage views (since 6.2 P6) | Put the hyphen only at the end of the custom name, such as `-A1-FC00` |
| VPLEX-33505 | The HTML5 UI doesn't handle mapping files when claiming Unity or VNX storage volumes | Use `array claim` with `--mapping-file` in the CLI |
| VPLEX-5582 | A migration started from one cluster's management server can show an error when viewed from the other | View it from the management server that started it |

---

## See also

- [Dell VPLEX — Common Issues](../common-issues/)
- [Dell RecoverPoint — Known Issues](../../recoverpoint/troubleshooting/known-issues.md)
