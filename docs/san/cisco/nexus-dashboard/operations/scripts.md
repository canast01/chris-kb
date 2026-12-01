---
tags:
  - operations
  - san
---
# Cisco Nexus Dashboard — Operations Scripts

*Applies to: Cisco MDS / NX-OS*
![Cisco Nexus Dashboard — Operations Scripts](../../../../assets/san-cisco-nexus-dashboard-operations-scripts.svg)

The old API examples here turned off certificate checks while sending a password, and some used addresses for the separate services in 3.x. **From 4.1.1, those services are part of one product.** Use the [API reference](https://developer.cisco.com/docs/nexus-dashboard/latest/) for your exact version. Keep certificate checks on, and treat a missing field as an error, not as zero.

**Stop using the old zoning export script.** If it's scheduled, turn it off. It could save nothing, or save an error message, and then **delete your older, valid exports** and report success. Use [Backup and Restore](../backup-restore/), and save zoning from the switches too (see [MDS](../../../mds/operations/backup-restore/)). See Cisco's [zoning guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/configuring-zoning.html).

**Stop using the old problem report.** It emailed **0 problems** when it couldn't read any data. Don't rely on its earlier reports. Set up alerts in Nexus Dashboard instead, and send a test alert. See [Detecting Anomalies](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/detecting-anomalies.html).

**Don't rely on the old firmware check.** It compared versions as text, so it got the order wrong (`8.4(10)` looked older than `8.4(2a)`). Check the versions in the web interface, or run `show version` on each switch. Compare them with Cisco's recommended release for that model.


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

- [Nexus Dashboard — Procedures](../procedures/)
- [Nexus Dashboard — CLI Reference](../cli-reference/)
- [Nexus Dashboard — Health Checks](../health-checks/)
