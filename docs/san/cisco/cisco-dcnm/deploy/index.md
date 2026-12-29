---
tags:
  - deployment
  - san
search:
  boost: 1.5
description: "Rebuild a Cisco DCNM 11.5(4) SAN server when you have to, and why a new installation should be Nexus Dashboard instead."
---
# Cisco DCNM — Initial Deployment

<div class="kb-summary">
Rebuild a DCNM server when you have to, and why a new installation should be Nexus Dashboard instead.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q: "Are you replacing a broken DCNM?" {shape: diamond}
nd: "Install Nexus Dashboard"
b: "Find the backup"
i: "Install the same version"
r: "Restore the backup"
v: "Check every fabric"
mv: "Plan the move"
q -> nd: "No"
q -> b: "Yes"
b -> i
i -> r
r -> v
v -> mv
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/deploy/index.md), and use this page only until then.

!!! danger "Don't install DCNM for a new site"
    Use [Nexus Dashboard](../../nexus-dashboard/deploy/index.md). The only good reason to install DCNM now is to **rebuild a broken server**, so that you can get your data out and move.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Backup:** the DCNM backup file, and the **exact version** it came from
- **Files:** the installer for that version, if Cisco still lets you download it
- **Network:** the old server's name and addresses, plus DNS and time servers
- **The old server:** turned off. Never run both with the same address

## Check the Size

| Size | CPUs | Memory | Disk |
|---|---|---|---|
| Lab | 8 | 24 GB | 500 GB |
| Production | 16 | 32 GB | 500 GB |
| With SAN Insights (Linux or appliance only) | 32 | 128 GB | 2 TB |

If the old Elasticsearch database is over **250 GB**, Cisco says you need more than 500 GB of disk. These sizes are from the [11.5(4) release notes](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/release-notes/cisco-dcnm-release-notes-1154/system_requirements.html).

## Install the Appliance

1. Deploy the OVA in vSphere, or start the server from the ISO
2. Open the console. When it's ready, it shows a **web address**
3. Open that address in a browser, and choose **Get Started**
4. Choose **Fresh installation with backup file for restore**, and select your backup
5. Follow the wizard with the **same** settings as the old server
6. Keep the passwords in your password vault. Don't send them in email or chat

The installer uses port **2443** until it finishes. For Windows, Linux or two servers, follow [Cisco's installation guide](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/installing_cisco_dcnm.html).

If you **don't** have a backup, don't rebuild DCNM. Install Nexus Dashboard and add the fabrics there, because the switches still have all their settings.

## Validate

```bash
appmgr status all
df -h
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

1. Log in to the web page
2. Go to **Inventory > Discovery > SAN Switches**, and check that every fabric is **managedContinuously**
3. Compare the zoning in DCNM with the switches
4. Install the last security update, and limit access. See [Hardening](../security/hardening.md)
5. [Make a new backup](../operations/backup-restore.md)

## Verify

- Every service is running, and people can log in
- Every fabric and switch is there
- You have a date for the move to Nexus Dashboard

## See also

- [Cisco DCNM — Install and Upgrade](../operations/install-upgrade.md)
- [Cisco DCNM — Escalation](../troubleshooting/escalation.md#move-to-nexus-dashboard)
