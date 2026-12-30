---
tags:
  - troubleshooting
  - nexus-dashboard
  - cisco
  - known-issues
description: "Known Nexus Dashboard limits and bugs that can lose data or block an upgrade, and how to find the bugs in your version."
---
# Cisco Nexus Dashboard — Known Issues and Error Codes

<div class="kb-summary">
Known Nexus Dashboard limits that can lose data or block an upgrade, and how to find the bugs in your version.

*Applies to: Cisco Nexus Dashboard 4.x*
</div>

```d2
direction: down
a: "Note the message and acs version"
q1: "Is it in the table below?" {shape: diamond}
fix: "Follow the advice"
q2: "Is it in the release notes?" {shape: diamond}
up: "Plan the workaround or upgrade"
tac: "Collect tech support, open a case"
a -> q1
q1 -> fix: "Yes"
q1 -> q2: "No"
q2 -> up: "Yes"
q2 -> tac: "No"
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's Nexus Dashboard 4.x guides. Nothing here was run on a real cluster. Version 3.x has different menus.

## Before you begin

Log in to a node as `rescue-user`:

```bash
acs version
acs health
```

## Known Limits

| Issue | What it means for you |
|---|---|
| **Versions older than 4.3.1.175** | They have critical security holes (September 2026). [Upgrade](../operations/install-upgrade.md), and see [Cisco's advisory](https://sec.cloudapps.cisco.com/security/center/content/CiscoSecurityAdvisory/cisco-sa-hardening-ndw1-psFvnrg) |
| Mail server entry with an empty name (CSCwv05468) | It stops an upgrade to 4.3.1. Correct it first |
| `acs reboot clean` on a cluster with one node (CSCwt42224) | It can break the cluster. Contact Cisco first |
| Nodes 1 second or more apart | The cluster becomes unreliable. Fix the time servers |
| No downgrades | You can't go back after an upgrade. Test your backup first |
| Virtual nodes on remote storage | Cisco doesn't support it in 4.3 |
| Standby nodes | They need a cluster of three or more. They only replace **primary** nodes |
| Changes during an upgrade | Don't add or change nodes until it's finished |

## Before an Upgrade

1. `acs health` must say `All components are healthy`
2. Make a backup, copy it off the cluster, and check that you have its encryption key
3. Check that your exact version can go straight to the new one
4. Read the release notes for **both** versions

See [Install and Upgrade](../operations/install-upgrade.md).

## Find Known Bugs

- Read the **release notes** on [Cisco's Nexus Dashboard page](https://www.cisco.com/c/en/us/support/data-center-analytics/nexus-dashboard/series.html)
- Search the exact message in the [Bug Search Tool](https://bst.cloudapps.cisco.com/bugsearch). You need a Cisco login
- Check [Cisco's security advisories](https://sec.cloudapps.cisco.com/security/center/publicationListing.x)

## See also

- [Nexus Dashboard — Common Issues](common-issues.md)
- [Nexus Dashboard — Escalation](escalation.md)
- [Cisco MDS — Known Issues](../../mds/troubleshooting/known-issues.md)
