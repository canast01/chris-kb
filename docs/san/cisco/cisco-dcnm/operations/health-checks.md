---
tags:
  - operations
  - san
description: "A short routine to check that a Cisco DCNM 11.5 server is running, sees every fabric and has a good backup."
---
# Cisco DCNM — Health Checks

<div class="kb-summary">
A short routine to check that DCNM is running, sees every fabric and has a good backup.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
a: "Services are running"
b: "Every fabric is managed"
c: "No new serious alarms"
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

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a login that can only read is enough for the web page. The disk check needs SSH
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** nothing in this routine changes anything

!!! warning "Old commands were removed"
    Older versions of this page had scripts, service names and folders that we couldn't find in Cisco's guides. **Don't use saved copies.**

## Run This Routine

| # | Check | Where | Good result |
|---|---|---|---|
| 1 | Services | **Administration > DCNM Server > Server Status** | Everything is running |
| 2 | Fabrics | **Inventory > Discovery > SAN Switches** | Each one is **managedContinuously** |
| 3 | Alarms | The alarm and event pages | Nothing serious that you can't explain |
| 4 | Performance data | Any switch's charts | The newest point is recent |
| 5 | Switch backups | **Configure > Backup > Switch Configuration** | Every switch has a recent copy |
| 6 | DCNM backup | Where you store the copies | A recent file, on **another** server |

!!! danger "Be careful on the Server Status page"
    Its **Actions** column can stop services, clean up performance data and **reinitialize the Elasticsearch database**. Only read the **Status** column in a health check.

On the appliance, also check the disk, memory and clock:

```bash
appmgr status all
df -h
free -h
date
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Write down how full each disk is. A number that grows every week matters more than one reading. If the clock is wrong, people may not be able to log in, and log times won't match the switches.

**If you have two servers**, check that the **Native HA** status is **OK**.

## Check the Zoning Matches

DCNM can show old information. On one switch in each fabric, compare the active zoning with what DCNM shows:

```bash
show zoneset active vsan 10
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`10` is an example VSAN. If they're different, trust the switch, then rediscover the fabric. See [Procedures](procedures.md#rediscover-a-fabric).

## Verify

- All six checks passed, or each failure has an owner
- You have a date for the move to Nexus Dashboard

## See also

- [Cisco DCNM — Common Issues](../troubleshooting/common-issues.md)
- [Cisco DCNM — CLI Reference](cli-reference.md)
