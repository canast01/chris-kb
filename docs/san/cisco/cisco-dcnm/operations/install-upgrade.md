---
tags:
  - operations
  - san
description: "Which Cisco DCNM versions can move to 11.5(4), how to prepare, and how to take DCNM off your MDS switches after you leave it."
---
# Cisco DCNM — Install and Upgrade

<div class="kb-summary">
Which DCNM versions can move to 11.5(4), how to prepare, and how to retire DCNM.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q1: "Which version do you have?" {shape: diamond}
a: "11.5(4)"
b: "11.5(1) or 11.5(2)"
c: "Older"
up: "Upgrade to 11.5(4)"
p: "Check the path with Cisco"
mv: "Move to Nexus Dashboard"
ret: "Retire DCNM"
q1 -> a
q1 -> b
q1 -> c
b -> up
c -> p
a -> mv
up -> mv
p -> mv
mv -> ret
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** root on the appliance, and its console
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** get approval, and agree on a time, before you change anything

!!! warning "Old commands were removed"
    Older versions of this page had scripts, service names and folders that we couldn't find in Cisco's guides. **Don't use saved copies.**

## Only Upgrade to Leave

The one good reason to upgrade DCNM now is that Cisco's move to Nexus Dashboard 4.1 starts from **11.5(4)**. See [Move to Nexus Dashboard](../troubleshooting/escalation.md#move-to-nexus-dashboard).

| You have | For SAN, on Windows, Linux or an appliance |
|---|---|
| **11.5(1)** or **11.5(2)** | An inline upgrade to 11.5(4), over the top of the old version |
| **11.5(3)** | Cisco doesn't list this release for SAN |
| **Older** | You'll need other steps first. Check [Cisco's upgrade matrix](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/upgrade/matrix/cisco-dcnm-upgrade-matrix-1154.html) |

Check that you can still download the files. Cisco may have removed them.

## Prepare

1. [Back up DCNM](backup-restore.md), and copy the backup to another server. **Read the SAN Insights note there first**
2. If it's a virtual machine, take a snapshot. Delete it soon after the upgrade works
3. Check the server's size against Cisco's list:

| Size | CPUs | Memory | Disk |
|---|---|---|---|
| Lab | 8 | 24 GB | 500 GB |
| Production | 16 | 32 GB | 500 GB |
| With SAN Insights (Linux or appliance) | 32 | 128 GB | 2 TB |

4. Close every copy of the **SAN Client** and **Device Manager**

## Upgrade an Appliance

Follow [Cisco's steps](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/upgrading_cisco_dcnm.html) for your install type. These points catch people out:

- **Use the console, not a plain SSH session.** If SSH disconnects, the upgrade can be left half done. Cisco also allows SSH inside a `screen` session
- Clear your browser's cache before you open DCNM again
- Your own web certificate may need attention. See [Encryption](../security/encryption.md)

If it fails, **don't run it again**. Save the messages, then go back to the snapshot or backup.

## Retire DCNM

Do this only when Nexus Dashboard manages every fabric, and you've kept a last backup. DCNM adds settings to your switches, so remove them.

First, see what's there. On **each** switch:

```bash
show snmp host
show snmp user
show logging server
show user-account
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Then remove only the lines that point to the **old DCNM server**, and the account that **only** DCNM used:

!!! danger "Check that nothing else uses them"
    Nexus Dashboard or your monitoring may use the same account or address. If it does, removing it stops your alerts. Get approval, and do one switch first.

To remove a line, find it in `show running-config`, and enter the same line with `no` in front. Test alerts, then save with `copy running-config startup-config`.

Turn the DCNM server off for a few weeks before you delete it.

## Verify

- `appmgr status all` shows every service running
- Every fabric is managed, and new data arrives
- After you retire DCNM, a test alert reaches the new system

## See also

- [Cisco DCNM — Backup and Restore](backup-restore.md)
- [Nexus Dashboard — Deploy](../../nexus-dashboard/deploy/index.md)
