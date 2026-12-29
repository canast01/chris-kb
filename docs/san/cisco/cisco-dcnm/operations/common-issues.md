---
tags:
  - operations
  - san
description: "Everyday Cisco DCNM SAN problems with a known cause: missing performance data, failed switch backups, and a SAN Client that will not start."
---
# Cisco DCNM — Known Issues

<div class="kb-summary">
Everyday DCNM SAN problems with a known cause, such as missing charts and failed switch backups.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q: "What isn't working?" {shape: diamond}
a: "Charts are missing"
b: "A switch backup failed"
c: "SAN Client won't start"
d: "The fabric looks out of date"
a1: "License and managed state"
b1: "SNMPv3 and file login"
c1: "The web certificate"
d1: "Rediscover the fabric"
q -> a
q -> b
q -> c
q -> d
a -> a1
b -> b1
c -> c1
d -> d1
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a DCNM login that can manage SAN fabrics
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** get approval, and agree on a time, before you change anything

If the web page won't open, or people can't log in, use [Troubleshooting — Common Issues](../troubleshooting/common-issues.md) instead.

!!! note "This page is about SAN"
    Older versions of this page covered VXLAN, VPC and "Out-of-Sync" switches. Those belong to DCNM's **LAN** mode, so they were removed.

## A Fabric Has No Performance Data

A fabric only appears under **Administration > Performance Setup > SAN Collections** if:

- its switches have a **license** in DCNM. Check **Administration > Manage Licensing > DCNM**
- its state is **managedContinuously**. Check **Inventory > Discovery > SAN Switches**

Then select what to collect, and choose **Apply**. DCNM asks to restart the performance collector, so there'll be a short gap in the charts.

## A Switch Backup Job Fails

| Cause | Fix |
|---|---|
| **"Switch is not managed using SNMPv3"**, or **Not Eligible** | Backup jobs need SNMPv3. Change how DCNM connects to the fabric |
| No login for the file server | Set it under **Administration > DCNM Server > Archive FTP Credentials**. **Choose SFTP or SCP**, because TFTP isn't encrypted |
| The switch already has a job | Each switch can only have one. Edit the job that's there |

## SAN Client or Device Manager Won't Start

If you use your own web certificate on an appliance, install the CA-signed certificate first, then **download the SAN Client again** from the web page. After an upgrade to 11.5(1) or later, Cisco also says to run `appmgr afw update-cert-dcnm-client` on the appliance.

## The Fabric Looks Out of Date

Rediscover it. See [Procedures](procedures.md#rediscover-a-fabric). **Don't delete the fabric and add it again** unless that fails, because deleting it stops its data collection.

## Verify

- New points appear on the charts
- The next switch backup job succeeds
- DCNM shows the same switches and zoning as the fabric

## See also

- [Cisco DCNM — Procedures](procedures.md)
- [Cisco DCNM — Health Checks](health-checks.md)
- [Cisco DCNM — Troubleshooting](../troubleshooting/index.md)
