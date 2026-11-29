---
tags:
  - netapp
  - operations
description: "What to check in SnapMirror before and after an ONTAP upgrade."
---
# SnapMirror — Install & Upgrade

<div class="kb-summary">
What to check in SnapMirror before and after an ONTAP upgrade.

*Applies to: SnapMirror*
</div>
![SnapMirror — Install & Upgrade](../../../../../assets/storage-netapp-snapmirror-operations-install-upgrade.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## ONTAP Version Compatibility

SnapMirror is part of ONTAP, so it isn't installed separately. Before you upgrade either
cluster:

1. Check **every** SnapMirror partner in NetApp's
   [version table](https://docs.netapp.com/us-en/ontap/data-protection/compatible-ontap-versions-snapmirror-concept.html).
   For XDP, it works in both directions, so **the destination doesn't have to be newer**.
   Other types have their own rules. Check each step of the upgrade.
2. List old DP relationships: `snapmirror show -type DP`. ONTAP 9.12.1 and later don't
   support them, so [convert them to XDP](https://docs.netapp.com/us-en/ontap/data-protection/convert-snapmirror-version-flexible-task.html)
   **before** you upgrade to one of those versions.
3. For active sync, follow its
   [upgrade guide](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/upgrade-revert-task.html)
   and check that your Mediator is compatible. NetApp recommends its automated upgrade
   (ANDU). Before and after, check that the relationships are in sync, both clusters can
   reach the Mediator, and every host can see its paths. **Don't quiesce active sync
   relationships.**
4. If the clusters were peered on ONTAP 9.5 or earlier, check their
   [encryption](../../security/encryption/) after both run 9.6 or later.

## Policy and Relationship Management

- Keep a list of every relationship, with its owner, RPO and policy
- Before you delete a relationship, confirm that nobody still needs its data. Then follow
  the [deletion steps](../procedures/#delete-a-relationship)

## Retention Cleanup

Use the retention rules in your SnapMirror policy, and check your legal and backup rules.
Don't delete snapshots by hand to clear an error.

---

## Verify

- The [health checks](../health-checks/) pass on both clusters
- A scheduled update has succeeded for every relationship that uses a schedule

---

## See also

- [Snapmirror — Procedures](../procedures/)
- [Snapmirror — Health Checks](../health-checks/)
- [Snapmirror — Deploy](../../deploy/)
