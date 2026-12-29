---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "What to do when Cisco DCNM fails now that Cisco support has ended: protect the switches, save the data and move to Nexus Dashboard."
---
# Cisco DCNM — Escalation

<div class="kb-summary">
What to do when DCNM fails, now that Cisco support has ended.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q1: "Have hosts lost storage?" {shape: diamond}
mds: "Open a Cisco case for the switches"
save: "Save DCNM's logs and backup"
q2: "Can DCNM be fixed safely?" {shape: diamond}
fix: "Fix it, then plan the move"
cli: "Manage the switches with SSH"
mv: "Move to Nexus Dashboard"
q1 -> mds: "Yes"
q1 -> save: "No"
save -> q2
q2 -> fix: "Yes"
q2 -> cli: "No"
fix -> mv
cli -> mv
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **Cisco won't fix DCNM problems or release security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md).

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.5 guides and its end-of-life notice. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

## Who Can Help

| Problem | Who to call |
|---|---|
| **Hosts have lost storage** | Cisco, for the **MDS switches**, if they have a contract. See [Cisco MDS — Escalation](../../mds/troubleshooting/escalation.md) |
| **DCNM itself is broken** | Cisco no longer supports it. Ask your Cisco partner, or the company that sold it to you, if they still help |
| **Moving to Nexus Dashboard** | Cisco, if you have a contract for Nexus Dashboard |

## Protect What You Have

1. **Don't restart, reinstall or upgrade yet.** Save the logs first. See [Collect the Logs](diagnostics.md#collect-the-logs)
2. Find your latest backup, and copy it somewhere else
3. If DCNM is a virtual machine, ask for a snapshot. It isn't a backup, so don't keep it for long
4. Save each switch's settings, because they don't depend on DCNM

!!! danger "Check for secrets before you share anything"
    Support files can contain passwords, keys, customer data and details about your systems. Get approval, and only upload them to your case in Cisco's Support Case Manager. If you find a secret, **don't send the file. Contact the security team.**

## Keep Working Without DCNM

Use SSH and the [MDS command reference](../../mds/operations/cli-reference.md). Send switch logs and alerts to your normal monitoring, because DCNM can't warn you now.

**Only make urgent zoning changes**, with a second person to check them.

## Move to Nexus Dashboard

Cisco has a [migration guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/41x/cisco-nexus-dashboard-deployment-guide-41x/nd-upgrade-dcnm.pdf) from **11.5(4)** to Nexus Dashboard 4.1:

1. If you have an older version, check with Cisco how to get to 11.5(4)
2. Back up DCNM with the **upgrade tool made for the release you're moving to**. A normal backup isn't enough
3. **Keep the encryption key safe.** You can't restore the backup without it
4. Build a **new** Nexus Dashboard cluster
5. Restore the backup there, and check every fabric before you turn off DCNM

If DCNM is already broken and you can't make that backup, build Nexus Dashboard and add the switches again. You keep the switches' settings, but lose DCNM's history.

## Verify resolution

- Hosts have all their paths
- You can manage every switch, with DCNM or without it
- The move has an owner and a date

## See also

- [Cisco DCNM — Common Issues](common-issues.md)
- [Cisco DCNM — Diagnostics](diagnostics.md)
- [Nexus Dashboard — Deploy](../../nexus-dashboard/deploy/index.md)
