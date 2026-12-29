---
tags:
  - operations
  - san
description: "Add and rediscover SAN fabrics, manage users, schedule switch backups and change zoning safely in Cisco DCNM 11.5."
---
# Cisco DCNM — Operations Procedures

<div class="kb-summary">
Add and rediscover SAN fabrics, schedule switch backups and change zoning safely in DCNM 11.5.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
a: "Create an SNMPv3 user on the switches"
b: "Add the fabric with a seed switch"
c: "Check that every switch appears"
d: "Assign licenses"
e: "Turn on performance data"
f: "Schedule switch backups"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a DCNM login that can manage SAN fabrics
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** get approval, and agree on a time, before you change anything

!!! note "This page is about SAN"
    Older versions covered VXLAN, PTP and a "Save & Deploy" step. Those belong to DCNM's LAN and media modes, so they were removed. In SAN mode, **zoning changes reach the switches when you activate them**.

## Add a Fabric

First, create an **SNMPv3** user for DCNM on the switches. Then:

1. Go to **Inventory > Discovery > SAN Switches**, and choose **Add**
2. Enter the address of one switch in the fabric. This is the **seed switch**, and DCNM finds the others from it
3. Tick **SNMP** to use SNMPv3, and enter the user name and password
4. Set **Auth-Privacy** to **SHA_AES**
5. If you only want some VSANs, use **Limit Discovery by VSAN**
6. Choose **Add**

Check that every switch appears, and that the state becomes **managedContinuously**. That state means DCNM keeps managing the fabric after a restart.

## Rediscover a Fabric

Use this when DCNM shows old information, or after you add a switch:

1. Go to **Inventory > Discovery > SAN Switches**
2. Tick the fabric, and choose **Rediscover**
3. Choose **Yes**, and wait for it to finish

**Purge** is different: it cleans the fabric's discovery table. **Delete** removes the fabric from DCNM, and stops collecting its data. Neither is a good first step.

## Turn On Performance Data

1. Check that the switches have licenses: **Administration > Manage Licensing > DCNM**
2. Go to **Administration > Performance Setup > SAN Collections**
3. Choose the fabric and what to collect, such as ISLs, hosts and storage
4. Choose **Apply**, then **Yes** to restart the collector

## Schedule Switch Backups

1. Set the file server login: **Administration > DCNM Server > Archive FTP Credentials**. Choose SFTP or SCP
2. Go to **Configure > Backup > Switch Configuration > Archive Jobs**, and choose **Add Job**
3. Set the time and how often it repeats, and choose the switches
4. After the first run, open one of the files and check that it's complete

Each switch can only have one job, and needs SNMPv3. These files can contain sensitive settings, so limit who can read them.

!!! danger "Restoring a switch isn't a routine task"
    **Restore Configuration to devices** changes a live switch. It can cut hosts off from storage. Compare the two files first, get approval, and only do it with working paths through the other fabric.

## Change Zoning

Use only **one** tool for a zoning change: DCNM or the switch's command line. Don't mix them.

1. Save the current zoning from the switch. See [Backup and Restore](backup-restore.md#save-the-zoning-too)
2. Check that every affected host has paths through the **other** fabric
3. Rediscover the fabric, so that you start from what's really there
4. Make the change in DCNM's zoning page, under **Configure > SAN**
5. Choose **Activate**, and **read the differences window before you confirm**. If it lists a zone that you didn't change, stop
6. Check the hosts' paths, then do the other fabric at a different time

!!! danger "Never use Deactivate to test"
    Deactivating a zoneset removes the active zoning. Hosts in that VSAN can lose their storage.

## Add Device Aliases on a Switch

Add aliases on one switch. Check every WWN first, and make sure nobody else has device alias changes open. `commit` can change **every switch that shares the device aliases**.

```text
show device-alias database
show device-alias status
configure terminal
device-alias database
device-alias name <alias> pwwn <pwwn>
exit
show device-alias database pending-diff
device-alias commit
```

Check the pending changes before you commit. To cancel them, use `device-alias abort`. See Cisco's [Fabric Configuration Guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x.html).

## Verify

- DCNM and the switches show the same zoning and devices
- Every host has all its paths, in both fabrics
- The change is written in your change records

## See also

- [Cisco DCNM — Access Control](../security/access-control.md)
- [Cisco DCNM — Health Checks](health-checks.md)
- [Cisco MDS — Procedures](../../mds/operations/procedures.md)
