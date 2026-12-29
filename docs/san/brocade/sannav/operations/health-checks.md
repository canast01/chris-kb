---
tags:
  - operations
  - san
description: "A short routine to check that a Brocade SANnav 3.0.x server is running, reaches every switch and has a good backup."
---
# Brocade SANnav — Health Checks

<div class="kb-summary">
A short routine to check that SANnav is running, reaches every switch and has a good backup.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
a: "Every service is running"
b: "Every switch is reachable"
c: "Charts have new data"
d: "Disk has free space"
e: "The backup is recent"
q: "Did all of them pass?" {shape: diamond}
ok: "Write down the date"
no: "Open the common issues page"
a -> b
b -> c
c -> d
d -> e
e -> q
q -> ok: "Yes"
q -> no: "No"
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a SANnav login, and the `sannavmgr` account on the server
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** this routine only reads information

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

## Run This Routine

**1. Check the server.**

```bash
df -h
free -h
timedatectl
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The clock must be synchronized. Charts can lose data if the clocks on SANnav and the switches don't match.

**2. Check the services.** As `sannavmgr`, open the menu. Choose **8**, then **2**. For disk use, choose **4**:

```bash
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If a service is down, wait up to **20 minutes**, because SANnav tries to start it again. If it's still down, see [Diagnostics](../troubleshooting/diagnostics.md).

**3. Check the fabrics.** Go to **SANnav > SAN Monitoring > Fabric Discovery**. Every fabric should be there, and every switch should be reachable.

**4. Check the alarms.** Open the **Alarms** page, and look at the current ones. SANnav sorts them by severity.

**5. Check the charts.** Open a busy port and look for data from the last few minutes. If a chart is empty, see [Charts Are Empty](../troubleshooting/common-issues.md#charts-are-empty).

**6. Check the backup.** Go to **SANnav > Services > SANnav Backup** and open **Outputs**. The last backup should be recent, and about the same size as the one before.

**7. Check the dates.** Look at when the web certificate and the license expire. A self-signed certificate from SANnav lasts **13 months**.

## How Often

| Check | How often |
|---|---|
| Services, switches and alarms | Every day |
| Backup result and disk space | Every week |
| Certificate, license and user list | Every month |
| Test a restore on another server | Every year, or after a big upgrade |

These times are a suggestion, not a Broadcom rule.

## Verify

- Every step passed, or has a ticket
- The date and result are written down

## See also

- [Brocade SANnav — Common Issues](../troubleshooting/common-issues.md)
- [Brocade SANnav — Backup and Restore](backup-restore.md)
- [Fabric OS — Health Checks](../../fabric-os/operations/health-checks.md)
