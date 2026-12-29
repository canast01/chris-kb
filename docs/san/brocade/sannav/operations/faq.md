---
tags:
  - sannav
  - faq
  - operations
description: "Short answers about Brocade SANnav 3.0.x: versions, sizing, adding fabrics, upgrades, backups, licenses and what happens if it stops."
---
# Brocade SANnav — Frequently Asked Questions

<div class="kb-summary">
Short answers about versions, sizing, upgrades, backups and logins.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
q: "Is SANnav working?" {shape: diamond}
a: "Manage the fabrics from SANnav"
b: "Manage the switches with SSH"
f: "Check the services"
q -> a: "Yes"
q -> b: "No"
b -> f
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## General

**Q: What SANnav version is recommended?**
A: Check Broadcom's support pages for your switches. On 2026-12-29, Broadcom's 3.0.1x guide covered **3.0.1, 3.0.1a and 3.0.1b**. Read the [release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes) for the exact version before you choose.

**Q: How do I see which version I have?**
A: Open **About SANnav** in the web page.

**Q: What happens if SANnav stops working?**
A: Storage traffic normally keeps going, because SANnav only manages the switches. You lose its alerts and charts. You can still manage each switch with SSH.

**Q: How big should the server be?**
A: Up to 3,000 ports needs 16 CPUs and 48 GB of memory. Up to 15,000 ports needs 24 CPUs and 96 GB. See [Check the Size](../deploy/index.md#check-the-size).

## Configuration

**Q: How do I add a fabric?**
A: Use **SANnav > SAN Monitoring > Fabric Discovery**, then **+**. See [Add a Fabric](procedures.md#add-a-fabric).

**Q: Can I create my own roles?**
A: Yes. You can create roles and areas of responsibility, which limit the fabrics a person can see. See [Access Control](../security/access-control.md).

**Q: How do switches send performance data?**
A: Newer switches send it to SANnav all the time, which is called streaming. That needs ports 18082 and 19094 open **into** SANnav. For Fibre Channel ports, it needs Fabric OS 9.0 or later. SANnav reads older switches with SNMPv3.

**Q: Can I change the server's IP address?**
A: Not simply. Broadcom says you have to back up, uninstall, change the address, install again and restore. See [Change the Address Later](../deploy/index.md#change-the-address-later).

## Operations

**Q: How do I upgrade SANnav without losing history?**
A: Check the path, back up with the optional data, and upgrade in the right order. See [Install and Upgrade](install-upgrade.md).

**Q: Can I update Linux on the SANnav appliance?**
A: Only with Broadcom's OS update package for SANnav. See [Hardening](../security/hardening.md#keep-it-updated).

**Q: How do I restart SANnav?**
A: Log in as `sannavmgr`, open the `sannavcc` menu, and choose **5**. See the [CLI Reference](cli-reference.md#open-the-sannav-menu).

## Troubleshooting

**Q: Why can't SANnav reach a switch?**
A: Most often, a port is closed or the login changed. See [Troubleshooting](../troubleshooting/common-issues.md#sannav-cant-find-or-reach-a-switch).

**Q: Why is SANnav slow?**
A: Check that the server still meets the size for your number of ports, and that its memory is reserved in VMware. The menu's choice **8**, then **1**, checks this. Also check that the disk isn't full.

## Backup and Recovery

**Q: How often should I back up SANnav?**
A: Broadcom recommends a full backup every week. Keep copies on another server. See [Backup and Restore](backup-restore.md).

**Q: Can I go back to the old version if an upgrade fails?**
A: Only by building a server with the **same old version, build and CSI patches**, then restoring your backup there. Plan this before you upgrade.

**Q: Can I use VM snapshots instead?**
A: No. Broadcom doesn't support them for backing up SANnav.

## See also

- [Brocade SANnav — Operations](index.md)
- [Brocade SANnav — Troubleshooting](../troubleshooting/index.md)
