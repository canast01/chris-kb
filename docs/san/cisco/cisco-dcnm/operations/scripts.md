---
tags:
  - operations
  - san
---
# Cisco DCNM — Operations Scripts

*Applies to: Cisco MDS / NX-OS*
![Cisco DCNM — Operations Scripts](../../../../assets/san-cisco-cisco-dcnm-operations-scripts.svg)

!!! danger "DCNM is no longer supported"
    Cisco support ended on **April 30, 2026** for DCNM [11.5(1)-11.5(4)](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html), and on
    **October 31, 2025** for [11.0-11.4](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-manager-11-0x-11-4x-eol.html). Cisco names Nexus Dashboard Fabric
    Controller (NDFC) as the replacement. Plan your move, and use these pages only to run
    DCNM until then.

The old examples here weren't reliable. Their login check passed **even when the login failed**, and they turned off certificate checks. Cisco's [REST guide for DCNM 10.3(1)](https://developer.cisco.com/docs/data-center-network-manager/10-3-1/) uses a `DCNM-Token` header, not cookies. If you still need the API, check the API docs for your version. Otherwise, use the new API when you move to NDFC.

**Stop using the old zoning export script.** If it's scheduled, turn it off. It could save an error message as a backup, report success and then **delete your older, valid exports**. Save zoning from the switches instead: see [Backup and Restore](../backup-restore/).

**Don't rely on the old firmware check.** It compared versions as text, so it said `8.4(10)` and `10.1(1)` were older than `8.4(2a)`. It also skipped models that weren't on its list. Run `show version` on each switch, and compare the result with Cisco's recommended release for that model.


## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Cisco Dcnm — Procedures](../procedures/)
- [Cisco Dcnm — CLI Reference](../cli-reference/)
- [Cisco Dcnm — Health Checks](../health-checks/)
