---
tags:
  - netapp
  - operations
description: "What the Keystone scripts check, and why the old ones were removed."
---
# NetApp Keystone — Script Reference

<div class="kb-summary">
What the Keystone scripts check, and why the old ones were removed.

*Applies to: Keystone STaaS*
</div>
![NetApp Keystone — Script Reference](../../../../../assets/storage-netapp-keystone-operations-scripts.svg)

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Current scripts

Get both scripts and their instructions from [Keystone — Scripts](../../scripts/):

| Script | What it checks |
|---|---|
| `keystone_usage.py` | Whether usage is above committed capacity, and whether any expected data is missing or too old |
| `collector_health.sh` | The Collector's overall health |

Both are read-only and return 0 (OK), 2 (problem) or 3 (**UNKNOWN**). Alert on 2 **and** 3.
They don't check whether uploads are working.

## Subscription Utilization Report

`keystone_usage.py` replaces the old CSV report, which used an API address and field names
that aren't in the NetApp guides used here. To save usage data, follow the
[report steps](procedures.md#generate-a-consumption-report).

## ONTAP Volume Usage Snapshot

The old script put the ONTAP password on the command line and **turned off certificate
checks**. Use the read-only command in
[Usage Reporting](../../usage-reporting/) instead.

## Keystone Collector Health Monitor

`collector_health.sh` replaces the old script, which used a `keystone-collector` command
that isn't in the NetApp guides used here. Check the `ks-collector` log for uploads.

## Verify

- The Collector returns `200`, and its log shows successful uploads
- The dashboard shows usage dated after the change
- Subscriptions, service levels and committed capacity match your agreement

---

## See also

- [Keystone — Procedures](../procedures/)
- [Keystone — CLI Reference](../cli-reference/)
- [Keystone — Health Checks](../health-checks/)
